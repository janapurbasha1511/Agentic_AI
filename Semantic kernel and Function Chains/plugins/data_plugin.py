"""Loading and cleaning functions."""
from pathlib import Path

import pandas as pd
from semantic_kernel.functions import kernel_function

REQUIRED = ["order_id", "order_date", "area", "item", "category",
            "quantity", "unit_price", "delivery_minutes"]


class DataPlugin:
    @kernel_function(name="load_data", description="Load and validate a grocery orders CSV")
    def load_data(self, file_path: str) -> list:
        path = Path(file_path)
        if not path.is_file():
            raise FileNotFoundError(f"File not found: {file_path}")
        if path.suffix.lower() != ".csv":
            raise ValueError("Only .csv files are supported")
        df = pd.read_csv(path)
        missing = [c for c in REQUIRED if c not in df.columns]
        if missing:
            raise ValueError(f"Missing columns: {missing}")
        if df.empty:
            raise ValueError("The file has no data rows")
        return df.to_dict("records")

    @kernel_function(name="clean_data", description="Remove bad rows and fill missing delivery times")
    def clean_data(self, data: list) -> list:
        df = pd.DataFrame(data)
        df["area"] = df["area"].astype("string").str.strip().str.title()
        df = df.drop_duplicates().copy()  # after tidying text, so near-copies match
        for col in ["quantity", "unit_price", "delivery_minutes"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")  # text becomes NaN
        # Rows without a usable quantity or price cannot give revenue, so drop them
        df = df.dropna(subset=["order_id", "area", "item", "quantity", "unit_price"])
        df = df[(df["quantity"] > 0) & (df["unit_price"] > 0)].copy()
        if df.empty:
            raise ValueError("No valid rows left after cleaning")
        # Delivery time is not needed for revenue, so impute it with the median
        df.loc[df["delivery_minutes"] < 0, "delivery_minutes"] = float("nan")
        median = df["delivery_minutes"].median()
        if pd.isna(median):
            raise ValueError("delivery_minutes has no valid values")
        df["delivery_minutes"] = df["delivery_minutes"].fillna(median)
        return df.to_dict("records")
