from src.data.ingestion.loader import DataLoader
from src.data.ingestion.transformer import DataTransformer

loader = DataLoader()

df = loader.load_orders()

orders = DataTransformer.transform_orders(df)

print(len(orders))

print(orders[0])