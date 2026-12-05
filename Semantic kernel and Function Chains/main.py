"""Entry point: python main.py [path/to/orders.csv]"""
import asyncio
import logging
import sys
from pathlib import Path

import pandas as pd

from service_wrapper import GroceryService, WorkflowError

ROOT = Path(__file__).parent


async def main() -> int:
    # Hide Semantic Kernel's own error logs; we print one clean message instead
    logging.getLogger("semantic_kernel").setLevel(logging.CRITICAL)
    file_path = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "data" / "grocery_orders.csv")
    service = GroceryService(output_dir=ROOT / "outputs")
    try:
        print("=== Single function: load_data ===")
        raw = await service.run_function("data", "load_data", file_path=file_path)
        print(f"{len(raw)} rows, {int(pd.DataFrame(raw).isna().sum().sum())} missing values")

        print("\n=== Chain 1: sales summary ===")
        await service.run_chain(service.SALES_CHAIN, file_path, name="sales")

        print("\n=== Chain 2: outlier orders ===")
        await service.run_chain(service.OUTLIER_CHAIN, file_path, name="outliers")
    except WorkflowError as exc:
        print(f"ERROR: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
