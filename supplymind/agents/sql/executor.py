import csv
import time
from pathlib import Path

from sqlalchemy import create_engine, inspect
from sqlalchemy.exc import SQLAlchemyError

from .validator import TABLES, SQLValidator


class InvalidQuery(ValueError):
    pass


def load_sample(engine):
    """Import only business fields. DataCo has one record per order item."""
    with engine.begin() as conn:
        if inspect(conn).has_table("orders"):
            return
        conn.exec_driver_sql(
            "CREATE TABLE orders(order_id INTEGER, order_date TEXT, category TEXT, product TEXT, region TEXT, sale_price REAL, profit REAL, quantity INTEGER, late INTEGER)"
        )
        with Path("data/DataCoSupplyChainDataset.csv").open(
            encoding="latin1", newline=""
        ) as fp:
            rows = csv.DictReader(fp)
            batch = []
            for row in rows:
                m, d, y = row["order date (DateOrders)"].split()[0].split("/")
                batch.append(
                    (
                        row["Order Id"],
                        f"{y}-{int(m):02}-{int(d):02}",
                        row["Category Name"],
                        row["Product Name"],
                        row["Order Region"],
                        row["Order Item Total"],
                        row["Order Profit Per Order"],
                        row["Order Item Quantity"],
                        row["Late_delivery_risk"],
                    )
                )
                if len(batch) == 5000:
                    conn.exec_driver_sql(
                        "INSERT INTO orders VALUES(?,?,?,?,?,?,?,?,?)", batch
                    )
                    batch = []
            if batch:
                conn.exec_driver_sql(
                    "INSERT INTO orders VALUES(?,?,?,?,?,?,?,?,?)", batch
                )


class SQLExecutor:
    def __init__(self, url=None):
        import os

        url = url or os.getenv("DATABASE_URL")
        if not url:
            Path(".runtime").mkdir(exist_ok=True)
            url = "sqlite:///.runtime/orders.db"
        self.engine = create_engine(url, pool_pre_ping=True)
        self.dialect = "sqlite" if self.engine.name == "sqlite" else "postgres"
        if self.dialect == "sqlite":
            load_sample(self.engine)

    def schema(self):
        inspector = inspect(self.engine)
        return (
            "\n".join(
                t + "(" + ", ".join(c["name"] for c in inspector.get_columns(t)) + ")"
                for t in sorted(TABLES.intersection(inspector.get_table_names()))
            )
            + "\nRevenue = SUM(sale_price), order count = COUNT(DISTINCT order_id)."
        )

    def execute(self, query):
        ok, reason = SQLValidator.validate(query, self.dialect)
        if not ok:
            raise InvalidQuery(reason)
        with self.engine.connect() as conn:
            if self.dialect == "postgres":
                conn.exec_driver_sql("SET TRANSACTION READ ONLY")
                conn.exec_driver_sql("SET LOCAL statement_timeout = '5s'")
            else:
                conn.exec_driver_sql("PRAGMA query_only=ON")
                deadline = time.monotonic() + 5
                conn.connection.set_progress_handler(
                    lambda: int(time.monotonic() > deadline), 10000
                )
            try:
                cursor = conn.exec_driver_sql(
                    query, execution_options={"no_parameters": True}
                )
                return [dict(row) for row in cursor.mappings().fetchmany(100)]
            except SQLAlchemyError as e:
                raise InvalidQuery("Check column names, data types and dialect.") from e
            finally:
                if self.dialect == "sqlite":
                    conn.connection.set_progress_handler(None, 0)

    def dashboard(self):
        return {
            "source": "DataCo · SQLite" if self.dialect == "sqlite" else "PostgreSQL",
            "totals": self.execute(
                "SELECT count(distinct order_id) AS orders,sum(sale_price) AS revenue,sum(profit) AS profit,sum(quantity) AS units FROM orders"
            )[0],
            "months": self.execute(
                "SELECT substr(cast(order_date as text),1,7) AS month,sum(sale_price) AS sales FROM orders GROUP BY 1 ORDER BY 1 DESC LIMIT 12"
            )[::-1],
            "categories": self.execute(
                "SELECT category,sum(sale_price) AS sales FROM orders GROUP BY category ORDER BY sales DESC LIMIT 6"
            ),
        }
