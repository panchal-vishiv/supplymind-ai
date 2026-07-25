from src.data.ingestion.loader import DataLoader
from src.data.ingestion.transformer import DataTransformer
from src.data.ingestion.generator import DataGenerator

loader = DataLoader()

df = loader.load_orders()

orders = DataTransformer.transform_orders(df)

shipments = DataGenerator.generate_shipments(orders)
inventory = DataGenerator.generate_inventory(orders)
transactions = DataGenerator.generate_financial_transactions(orders)

print("Orders:", len(orders))
print("Shipments:", len(shipments))
print("Inventory:", len(inventory))
print("Transactions:", len(transactions))
print("Inventory (first 5):", inventory[:5])