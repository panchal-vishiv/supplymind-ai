from src.graph.state import GraphState

from src.llm.client import llm

from src.supervisor.router import SupervisorRouter

from src.agents.sql.agent import SQLAgent
from src.agents.sql.executor import SQLExecutor
from src.agents.rag.agent import RAGAgent
from src.agents.analytics.agent import AnalyticsAgent
from src.agents.report.agent import ReportAgent


# -------------------------------------------------------------------
# Agent Instances
# -------------------------------------------------------------------

router = SupervisorRouter()

sql_agent = SQLAgent(llm)
sql_executor = SQLExecutor()

rag_agent = RAGAgent()
analytics_agent = AnalyticsAgent()
report_agent = ReportAgent()


# -------------------------------------------------------------------
# Supervisor Node
# -------------------------------------------------------------------

def supervisor_node(state: GraphState) -> GraphState:
    """
    Decide which workflow should handle the user's question.
    """

    route = router.route(state["question"])

    state["route"] = route
    state["success"] = True
    state["error"] = None

    return state


# -------------------------------------------------------------------
# SQL Generation Node
# -------------------------------------------------------------------

def sql_generation_node(state: GraphState) -> GraphState:
    """
    Generate SQL from the user's question.
    """

    response = sql_agent.run(state["question"])

    if not response["success"]:
        state["success"] = False
        state["error"] = response["error"]
        return state

    state["sql"] = response["sql"]

    state["success"] = True
    state["error"] = None

    return state


# -------------------------------------------------------------------
# Human Approval Node
# -------------------------------------------------------------------

def approval_node(state: GraphState) -> GraphState:
    """
    Human approval before executing SQL.
    """

    print("\n========== HUMAN APPROVAL ==========")
    print(f"Question:\n{state['question']}\n")

    print("Generated SQL:")
    print(state["sql"])

    print("====================================")

    choice = input("Approve execution? (y/n): ").strip().lower()

    state["approval"] = choice in ("y", "yes")

    return state


# -------------------------------------------------------------------
# SQL Execution Node
# -------------------------------------------------------------------

def sql_execution_node(state: GraphState) -> GraphState:
    """
    Execute the generated SQL.
    """

    try:
        results = sql_executor.execute(state["sql"])

        state["results"] = results
        state["row_count"] = len(results)

        state["success"] = True
        state["error"] = None

    except Exception as e:

        state["success"] = False
        state["error"] = str(e)

    return state


# -------------------------------------------------------------------
# RAG Node
# -------------------------------------------------------------------

def rag_node(state: GraphState) -> GraphState:
    """
    Execute the RAG Agent.
    """

    response = rag_agent.run(state["question"])

    if not response["success"]:
        state["success"] = False
        state["error"] = response["error"]
        return state

    state["answer"] = response["answer"]

    state["success"] = True
    state["error"] = None

    return state


# -------------------------------------------------------------------
# Analytics Node
# -------------------------------------------------------------------

def analytics_node(state: GraphState) -> GraphState:
    """
    Execute the Analytics Agent.
    """

    response = analytics_agent.run(
        question=state["question"],
        sql=state["sql"],
        results=state["results"],
        row_count=state["row_count"],
    )

    if not response["success"]:
        state["success"] = False
        state["error"] = response["error"]
        return state

    state["analysis"] = response["analysis"]

    state["success"] = True
    state["error"] = None

    return state


# -------------------------------------------------------------------
# Report Node
# -------------------------------------------------------------------

def report_node(state: GraphState) -> GraphState:
    """
    Execute the Report Agent.
    """

    response = report_agent.run(
        question=state["question"],
        sql=state["sql"],
        results=state["analysis"],
        row_count=state["row_count"],
    )

    if not response["success"]:
        state["success"] = False
        state["error"] = response["error"]
        return state

    state["report"] = response["report"]

    state["success"] = True
    state["error"] = None

    return state