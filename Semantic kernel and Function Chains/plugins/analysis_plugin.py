"""Revenue, summary and outlier functions."""
import pandas as pd
from semantic_kernel.functions import kernel_function


class AnalysisPlugin:
    @kernel_function(name="calculate_revenue", description="Add a revenue column to cleaned orders")
    def calculate_revenue(self, data: list) -> list:
        df = pd.DataFrame(data)
        df["revenue"] = df["quantity"] * df["unit_price"]
        return df.to_dict("records")

    @kernel_function(name="generate_summary", description="Summarise revenue and delivery performance")
    def generate_summary(self, data: list) -> str:
        data = pd.DataFrame(data)
        if "revenue" not in data.columns:
            raise ValueError("Run calculate_revenue before generate_summary")
        by_area = data.groupby("area")["revenue"].sum().sort_values(ascending=False)
        by_cat = data.groupby("category")["revenue"].sum().sort_values(ascending=False)
        top_item = data.groupby("item")["revenue"].sum().idxmax()
        lines = [
            "GROCERY ORDER SUMMARY",
            f"Valid orders: {len(data)}",
            f"Total revenue: Rs {data['revenue'].sum():,.0f}",
            f"Average order value: Rs {data['revenue'].mean():,.2f}",
            f"Average delivery time: {data['delivery_minutes'].mean():.1f} min",
            f"Top item by revenue: {top_item}",
            "",
            "Revenue by area:",
            *[f"  {k}: Rs {v:,.0f}" for k, v in by_area.items()],
            "",
            "Revenue by category:",
            *[f"  {k}: Rs {v:,.0f}" for k, v in by_cat.items()],
        ]
        return "\n".join(lines)

    @kernel_function(name="detect_outliers", description="Flag unusually large or small orders using IQR")
    def detect_outliers(self, data: list) -> list:
        data = pd.DataFrame(data)
        if "revenue" not in data.columns:
            raise ValueError("Run calculate_revenue before detect_outliers")
        q1, q3 = data["revenue"].quantile([0.25, 0.75])
        iqr = q3 - q1
        mask = (data["revenue"] < q1 - 1.5 * iqr) | (data["revenue"] > q3 + 1.5 * iqr)
        return data[mask].sort_values("revenue", ascending=False).to_dict("records")
