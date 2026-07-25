from src.data.ingestion.loader import DataLoader
from src.data.ingestion.transformer import DataTransformer
from src.data.ingestion.generator import DataGenerator
from src.data.ingestion.validator import DataValidator

from src.storage.sql.database import DatabaseClient


class ETLPipeline:

    def __init__(self):
        self.loader = DataLoader()
        self.db = DatabaseClient()

    def run(self):

        print("Loading dataset...")
        df = self.loader.load_orders()

        print("Transforming orders...")
        orders = DataTransformer.transform_orders(df)

        print("Generating shipments...")
        shipments = DataGenerator.generate_shipments(orders)

        print("Generating inventory...")
        inventory = DataGenerator.generate_inventory(orders)

        print("Generating financial transactions...")
        transactions = DataGenerator.generate_financial_transactions(
            orders
        )

        print("Validating...")

        orders = DataValidator.validate_orders(orders)
        shipments = DataValidator.validate_shipments(shipments)
        inventory = DataValidator.validate_inventory(inventory)
        transactions = DataValidator.validate_transactions(transactions)

        print("Loading into PostgreSQL...")

        self.db.load_all_data(
            {
                "orders": orders,
                "shipments": shipments,
                "inventory": inventory,
                "transactions": transactions,
            }
        )

        print(self.db.get_table_counts())

        self.db.close()