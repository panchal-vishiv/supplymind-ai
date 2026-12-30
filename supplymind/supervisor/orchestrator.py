import os
import secrets
from threading import Lock

from langgraph.types import Command

from supplymind.graph.workflow import build_graph


class StaleApproval(Exception):
    pass


class Orchestrator:
    def __init__(self, db, library, saver):
        self.graph = build_graph(db, library, saver)
        self.locks = [Lock() for _ in range(32)]

    def run(self, question, context=""):
        return self._invoke(
            secrets.token_hex(24), {"question": question, "context": context}
        )

    def resume(self, run_id, approval_id, approve):
        config = {"configurable": {"thread_id": run_id}}
        with self.locks[hash(run_id) % len(self.locks)]:
            pending = self.graph.get_state(config).interrupts
            if not pending or pending[0].id != approval_id:
                raise StaleApproval()
            return self._invoke(run_id, Command(resume=approve))

    def _invoke(self, run_id, value):
        return next(
            event["result"]
            for event in self._events(run_id, value, False)
            if "result" in event
        )

    def stream(self, question, context):
        yield from self._events(
            secrets.token_hex(24), {"question": question, "context": context}, True
        )

    def _events(self, run_id, value, streaming):
        config = {"configurable": {"thread_id": run_id}}
        from supplymind.metrics import Trace

        trace = Trace()
        config["callbacks"] = [trace]
        if os.getenv("OPIK_API_KEY"):
            from opik.integrations.langchain import OpikTracer

            config["callbacks"].append(OpikTracer(project_name="supplymind"))
        try:
            if streaming:
                state = {}
                for kind, chunk in self.graph.stream(
                    value, config, stream_mode=["messages", "updates"]
                ):
                    if kind == "messages":
                        msg, meta = chunk
                        if (
                            meta.get("langgraph_node") == "retrieve"
                            and isinstance(msg.content, str)
                            and msg.content
                        ):
                            yield {"token": msg.content}
                    else:
                        for node, update in chunk.items():
                            if node == "__interrupt__":
                                state[node] = update
                            elif isinstance(update, dict):
                                state.update(update)
                                yield {"step": node}
            else:
                state = self.graph.invoke(value, config)
        except Exception:
            trace.finish("Failed", "Workflow")
            raise
        status = (
            "Awaiting approval"
            if state.get("__interrupt__")
            else "Rejected"
            if state.get("error") == "Query rejected."
            else "Failed"
            if state.get("error")
            else "Completed"
        )
        trace.finish(status, state.get("route", "Workflow"))
        yield {"result": self._response(state, run_id)}

    @staticmethod
    def _response(state, run_id):
        if state.get("__interrupt__"):
            item = state["__interrupt__"][0]
            return dict(
                success=True,
                agent=state["route"],
                run_id=run_id,
                approval_id=item.id,
                **item.value,
            )
        if state.get("error"):
            return {"success": False, "error": state["error"]}
        if "report" in state:
            return {"success": True, "agent": "report", "report": state["report"]}
        if "answer" in state:
            return {
                "success": True,
                "agent": "rag",
                "answer": state["answer"],
                "sources": state["sources"],
            }
        return {
            "success": True,
            "agent": "sql",
            "sql": state["sql"],
            "results": state["results"],
            "row_count": len(state["results"]),
        }
