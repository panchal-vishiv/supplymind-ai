from src.data.ingestion.loader import DataLoader

loader = DataLoader()

df = loader.load_orders()

print(df.shape)
print(df.columns.tolist())
print(df.head())