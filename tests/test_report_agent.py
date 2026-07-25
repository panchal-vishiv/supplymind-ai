from src.agents.sql.agent import SQLAgent
from src.agents.report.agent import ReportAgent
from src.llm.client import llm

sql_agent = SQLAgent(llm)
report_agent = ReportAgent()

question = "Show top 5 selling products"

sql_response = sql_agent.run(question)

if sql_response["success"]:
    report = report_agent.run(
        question=question,
        sql=sql_response["sql"],
        results=sql_response["results"],
        row_count=len(sql_response["results"]),
    )

    print(report["report"])
