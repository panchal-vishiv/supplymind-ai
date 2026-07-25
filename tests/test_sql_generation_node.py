from src.graph.nodes import sql_generation_node

state = {
    "question": "Show top 5 selling products",
    "route": "sql",
    "approval": None,
    "sql": None,
    "results": None,
    "row_count": 0,
    "analysis": None,
    "report": None,
    "answer": None,
    "success": True,
    "error": None,
}

result = sql_generation_node(state)

print(result)
