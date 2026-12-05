"""Run with: python -m unittest -v"""
import logging
import tempfile
import unittest
from pathlib import Path

from service_wrapper import GroceryService, WorkflowError

DATA = Path(__file__).parent.parent / "data"
logging.getLogger("semantic_kernel").setLevel(logging.CRITICAL)


class WorkflowTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.service = GroceryService(output_dir=self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    async def chain(self, path):
        return await self.service.run_chain(self.service.SALES_CHAIN, str(path), verbose=False)

    async def test_small_file_totals(self):
        summary = await self.chain(DATA / "sample_small.csv")
        self.assertIn("Valid orders: 2", summary)
        self.assertIn("Total revenue: Rs 222", summary)  # 2*66 + 1*90

    async def test_cleaning_removes_bad_values(self):
        run = self.service.run_function
        raw = await run("data", "load_data", file_path=str(DATA / "grocery_orders.csv"))
        clean = await run("data", "clean_data", data=raw)
        self.assertLess(len(clean), len(raw))
        self.assertTrue(all(r["quantity"] > 0 and r["delivery_minutes"] >= 0 for r in clean))
        self.assertEqual(len({r["order_id"] for r in clean}), len(clean))
        self.assertEqual(len({r["area"] for r in clean}), 5)

    async def test_manual_matches_chain(self):
        run = self.service.run_function
        path = str(DATA / "grocery_orders.csv")
        value = await run("data", "load_data", file_path=path)
        value = await run("data", "clean_data", data=value)
        value = await run("analysis", "calculate_revenue", data=value)
        manual = await run("analysis", "generate_summary", data=value)
        self.assertEqual(manual, await self.chain(path))

    async def test_invalid_inputs(self):
        cases = {
            "nope.csv": "File not found",
            "sample_bad_columns.csv": "Missing columns",
            "sample_empty.csv": "no data rows",
            "sample_all_invalid.csv": "No valid rows",
            "make_data.py": "Only .csv",
        }
        for name, message in cases.items():
            with self.subTest(name), self.assertRaisesRegex(WorkflowError, message):
                await self.chain(DATA / name)

    async def test_summary_needs_revenue(self):
        with self.assertRaisesRegex(WorkflowError, "calculate_revenue"):
            await self.service.run_function("analysis", "generate_summary", data=[{"area": "Garia"}])


if __name__ == "__main__":
    unittest.main()
