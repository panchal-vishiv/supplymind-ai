from src.data.ingestion.loader import DataLoader
from src.data.ingestion.transformer import DataTransformer
from src.data.ingestion.generator import DataGenerator
from src.data.ingestion.validator import DataValidator

loader = DataLoader()

df = loader.load_orders()

orders = DataTransformer.transform_orders(df)

orders = DataValidator.validate_orders(orders)

shipments = DataValidator.validate_shipments(
    DataGenerator.generate_shipments(orders)
)

inventory = DataValidator.validate_inventory(
    DataGenerator.generate_inventory(orders)
)

transactions = DataValidator.validate_transactions(
    DataGenerator.generate_financial_transactions(orders)
)

print(len(orders))
print(len(shipments))
print(len(inventory))
print(len(transactions))