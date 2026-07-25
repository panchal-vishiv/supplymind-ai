from pathlib import Path

import pandas as pd


class DataLoader:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)

    def load_csv(self, filename: str) -> pd.DataFrame:
        file_path = self.data_dir / filename

        if not file_path.exists():
            raise FileNotFoundError(f"{file_path} not found")

        encodings = [
            "utf-8",
            "latin-1",
            "iso-8859-1",
            "cp1252",
        ]

        for encoding in encodings:
            try:
                return pd.read_csv(file_path, encoding=encoding)
            except UnicodeDecodeError:
                continue

        raise ValueError(f"Unable to read {filename}")

    def clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()

        df.columns = (
            df.columns.str.strip()
            .str.replace("\n", " ")
            .str.replace("  ", " ")
        )

        df.drop_duplicates(inplace=True)

        return df

    def load_orders(self) -> pd.DataFrame:
        df = self.load_csv("DataCoSupplyChainDataset.csv")
        return self.clean_dataframe(df)