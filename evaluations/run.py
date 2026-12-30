"""Small, reproducible development benchmark. No automatic approval on production databases."""

import asyncio
import json
import os
import sys
from math import isclose
from pathlib import Path
from statistics import mean
from time import perf_counter

import numpy as np

from supplymind.agents.rag.generator import RAGGenerator
from supplymind.agents.rag.retriever import RAGRetriever
from supplymind.agents.sql.executor import SQLExecutor
from supplymind.llm.client import get_model

CASES = json.loads(Path(__file__).with_name("cases.json").read_text())


def matches(rows, reference):
    def equal(a, b):
        if type(a) in (int, float) and type(b) in (int, float):
            return isclose(a, b, rel_tol=1e-8, abs_tol=0.005)
        return a == b

    return len(rows) == len(reference) and all(
        len(x) == len(y) and all(equal(a, b) for a, b in zip(x.values(), y.values()))
        for x, y in zip(rows, reference)
    )


def sql_cases(live):
    db = SQLExecutor("sqlite:///.runtime/benchmark.db")
    for question, sql in CASES["sql"]:
        ref = db.execute(sql)
        if not live:
            yield {"question": question, "reference": ref}
            continue
        start = perf_counter()
        correct = executed = first = False
        try:
            # Isolate SQL generation from routing and only exercise the sample DB.
            from supplymind.graph.nodes import Nodes

            nodes = Nodes(db, None)
            state = {"question": question}
            for attempt in range(2):
                state.update(nodes.generate(state))
                if state["error"]:
                    continue
                state.update(nodes.execute({**state, "approved": True}))
                if not state["error"]:
                    executed = True
                    correct = matches(state["results"], ref)
                    first = correct and attempt == 0
                    break
        except Exception as exc:  # noqa: BLE001 - provider errors count as failed cases
            print(type(exc).__name__, file=sys.stderr)
        yield {
            "question": question,
            "correct": correct,
            "first": first,
            "executed": executed,
            "seconds": perf_counter() - start,
        }


async def with_quota(call, *args, **kwargs):
    """Retry just the throttled API call, including LangChain-wrapped 429s."""
    import re
    from inspect import isawaitable

    for attempt in range(9):
        try:
            result = call(*args, **kwargs)
            return await result if isawaitable(result) else result
        except Exception as exc:
            if (
                getattr(exc, "status_code", None) != 429
                and "RateLimitError" not in type(exc).__name__
            ):
                raise
            headers = getattr(getattr(exc, "response", None), "headers", {})
            waits = [min(60, 3 * 2**attempt)]
            for key, scale in (("retry-after", 1), ("retry-after-ms", 0.001)):
                try:
                    waits.append(float(headers.get(key, "")) * scale)
                except ValueError:
                    pass
            hint = re.search(r"try again in ([\d.hms ]+)", str(exc), re.I)
            if hint:
                waits.append(
                    sum(
                        float(n) * {"ms": 0.001, "s": 1, "m": 60, "h": 3600}[u]
                        for n, u in re.findall(r"(\d+(?:\.\d+)?)\s*(ms|s|m|h)", hint[1])
                    )
                )
            delay = max(waits) + 1
            if attempt == 8 or delay > 300 or "per day" in str(exc).lower():
                raise SystemExit(
                    "Quota still exhausted. Wait for reset and rerun the same command to resume."
                ) from None
            print(
                f"Rate limited. Waiting {delay:.1f}s before retry {attempt + 1}/8.",
                file=sys.stderr,
                flush=True,
            )
            await asyncio.sleep(delay)


def progress_file(library, model, endpoint):
    from hashlib import sha256

    digest = sha256(
        json.dumps([model, endpoint, get_model().model_name, CASES["rag"]]).encode()
    )
    digest.update(Path(__file__).read_bytes())
    for path in library.files():
        digest.update(str(path).encode())
        digest.update(path.read_bytes())
    folder = Path(".runtime/rag-progress")
    folder.mkdir(parents=True, exist_ok=True)
    return folder / (digest.hexdigest() + ".json")


def save_progress(path, state):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, allow_nan=False), encoding="utf-8")
    tmp.replace(path)


def make_judge(client, model):
    """Use Groq's strict schema support with local validation of every result."""
    from openai import BadRequestError
    from pydantic import ValidationError
    from ragas.llms.base import InstructorBaseRagasLLM

    class GroqJudge(InstructorBaseRagasLLM):
        def generate(self, prompt, response_model):
            raise NotImplementedError("Use async RAGAS metrics via ascore.")

        async def agenerate(self, prompt, response_model):
            schema = response_model.model_json_schema()
            for obj in [schema, *schema.get("$defs", {}).values()]:
                if obj.get("type") == "object":
                    obj["additionalProperties"] = False
                    obj["required"] = list(obj["properties"])
                    for name in ("verdict", "attributed"):
                        if name in obj["properties"]:
                            obj["properties"][name]["enum"] = [0, 1]
            spec = {"name": response_model.__name__, "strict": True, "schema": schema}
            for attempt in range(3):
                args = (
                    {"response_format": {"type": "json_schema", "json_schema": spec}}
                    if not attempt
                    else {}
                )
                instruction = "Return only a JSON object matching the schema. Use integer 0 or 1 for binary labels. No markdown or reasoning outside the JSON."
                if attempt:
                    instruction += " Schema: " + json.dumps(schema)
                try:
                    result = await with_quota(
                        client.chat.completions.create,
                        model=model,
                        temperature=0,
                        max_completion_tokens=4096,
                        messages=[
                            {"role": "system", "content": instruction},
                            {"role": "user", "content": prompt},
                        ],
                        **args,
                    )
                except BadRequestError as exc:
                    if attempt or not any(
                        k in str(exc).lower()
                        for k in ("json", "schema", "response_format")
                    ):
                        raise
                    continue
                choice = result.choices[0]
                raw = (choice.message.content or "").strip()
                if raw.startswith("```") and raw.endswith("```"):
                    raw = raw[3:-3].removeprefix("json").strip()
                try:
                    if choice.finish_reason == "length":
                        raise ValueError("Incomplete judge response")
                    value = response_model.model_validate_json(raw, strict=True)
                    fields = value.model_dump()
                    for key in ("classifications", "statements"):
                        if key in fields and not fields[key]:
                            raise ValueError("Empty judge response")
                    for item in [
                        fields,
                        *fields.get("classifications", []),
                        *fields.get("statements", []),
                    ]:
                        if isinstance(item, dict) and any(
                            item.get(k, 0) not in (0, 1)
                            for k in ("verdict", "attributed")
                        ):
                            raise ValueError("Nonbinary label")
                    return value
                except (ValidationError, ValueError):
                    if attempt == 2:
                        raise RuntimeError(
                            f"Invalid {response_model.__name__} after three attempts. No score recorded."
                        ) from None

    return GroqJudge()


async def rag_cases():
    from openai import AsyncOpenAI
    from ragas.llms import llm_factory
    from ragas.metrics.collections import ContextPrecision, ContextRecall, Faithfulness

    client = AsyncOpenAI(
        max_retries=0,
        api_key=os.environ["OPENROUTER_API_KEY"],
        base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
    )
    model = os.getenv("JUDGE_MODEL") or get_model().model_name
    async with client:
        judge = (
            make_judge(client, model)
            if client.base_url.host == "api.groq.com"
            else llm_factory(model, client=client)
        )
        print(f"Judge: {model}", file=sys.stderr)
        library = RAGRetriever()
        path = progress_file(library, model, str(client.base_url))
        state = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        library.index()
        for mode in ("dense", "hybrid", "rerank"):
            results = []
            for index, (question, ref) in enumerate(CASES["rag"]):
                key = f"{mode}-{index}"
                saved = state.setdefault(key, {})
                row = saved.setdefault("row", {"question": question})
                print(mode, question, file=sys.stderr, flush=True)
                if "Faithfulness" in row:
                    results.append(row)
                    continue
                start = perf_counter()
                docs = library.retrieve(question, mode=mode)
                if "answer" not in saved:
                    saved["answer"] = await with_quota(
                        RAGGenerator().generate, question, docs
                    )
                    row["seconds"] = perf_counter() - start
                    save_progress(path, state)
                answer = saved["answer"]
                inputs = {
                    "user_input": question,
                    "retrieved_contexts": [d.page_content for d in docs],
                }
                for metric in (ContextPrecision, ContextRecall, Faithfulness):
                    if metric.__name__ in row:
                        continue
                    target = (
                        {"response": answer}
                        if metric is Faithfulness
                        else {"reference": ref}
                    )
                    row[metric.__name__] = (
                        await metric(llm=judge).ascore(**inputs, **target)
                    ).value
                    save_progress(path, state)
                results.append(row)
            summarize(mode, results)
        path.unlink(missing_ok=True)


def routing(live):
    from supplymind.supervisor.router import SupervisorRouter
    from supplymind.demo import choose
    from supplymind.agents.rag.retriever import RAGRetriever
    from supplymind.demo import search

    library = RAGRetriever(uploads=Path(".runtime/no-uploads"))
    rows = []
    prompts = [
        ("Show sales by region", "sql"),
        ("Top 5 products by revenue", "sql"),
        ("Show total revenue", "sql"),
        ("How many orders?", "sql"),
        ("Generate a sales report", "analytics_report"),
        ("Generate a sales performance report", "analytics_report"),
    ]
    prompts.extend((q, "rag") for q, _ in CASES["rag"])
    for question, label in prompts:
        start = perf_counter()
        route = SupervisorRouter().route(question) if live else choose(question)[0]
        rows.append(
            {
                "question": question,
                "correct": route == label,
                "seconds": perf_counter() - start,
            }
        )
    summarize("routing" if live else "demo-routing", rows)
    if not live:
        hits = []
        for (q, _), page in zip(CASES["rag"], [1, 2, 3, 4], strict=True):
            start = perf_counter()
            sources = search(library, q)["sources"]
            hits.append(
                {
                    "question": q,
                    "hit": bool(
                        sources
                        and sources[0] == {"source": "Operations.pdf", "page": page}
                    ),
                    "seconds": perf_counter() - start,
                }
            )
        summarize("demo-search", hits)


def summarize(mode, rows):
    from datetime import datetime, timezone

    scores = {
        k: mean(float(r[k]) for r in rows)
        for k in rows[0]
        if k not in ("question", "seconds")
    }
    p50, p95 = np.percentile([r["seconds"] for r in rows], [50, 95])
    result = {
        "mode": mode,
        "n": len(rows),
        "model": "Local rules" if mode.startswith("demo") else get_model().model_name,
        "scores": scores,
        "p50_seconds": p50,
        "p95_seconds": p95,
        "cases": rows,
        "at": datetime.now(timezone.utc).isoformat(),
    }
    dest = Path(".runtime/scores") / (mode + ".json")
    dest.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(result, allow_nan=False)
    tmp = dest.with_suffix(".tmp")
    tmp.write_text(payload)
    tmp.replace(dest)
    print(payload)


if __name__ == "__main__":
    Path(".runtime").mkdir(exist_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else "references"
    if mode == "references":
        print(json.dumps(list(sql_cases(False))))
    elif mode in ("demo", "routing"):
        routing(mode == "routing")
    elif mode == "sql":
        get_model()
        summarize(mode, list(sql_cases(True)))
    elif mode == "rag":
        asyncio.run(rag_cases())
    else:
        raise SystemExit("Use references, demo, routing, sql or rag")
