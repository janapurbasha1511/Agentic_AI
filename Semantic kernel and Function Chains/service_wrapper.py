"""Service wrapper that registers plugins and runs function chains through Semantic Kernel."""
from pathlib import Path

import pandas as pd
from semantic_kernel import Kernel
from semantic_kernel.functions import KernelArguments

from plugins.analysis_plugin import AnalysisPlugin
from plugins.data_plugin import DataPlugin


class WorkflowError(Exception):
    """Raised when any step of a workflow fails."""


class GroceryService:
    # Each step: (plugin name, function name, name of the argument it receives)
    SALES_CHAIN = [
        ("data", "load_data", "file_path"),
        ("data", "clean_data", "data"),
        ("analysis", "calculate_revenue", "data"),
        ("analysis", "generate_summary", "data"),
    ]
    OUTLIER_CHAIN = SALES_CHAIN[:3] + [("analysis", "detect_outliers", "data")]

    def __init__(self, output_dir="outputs"):
        self.kernel = Kernel()
        self.kernel.add_plugin(DataPlugin(), plugin_name="data")
        self.kernel.add_plugin(AnalysisPlugin(), plugin_name="analysis")
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    async def run_function(self, plugin: str, function: str, **kwargs):
        """Run one registered function and return its value."""
        try:
            result = await self.kernel.invoke(
                plugin_name=plugin, function_name=function,
                arguments=KernelArguments(**kwargs),
            )
        except Exception as exc:
            # Semantic Kernel wraps the real error; dig out the original message
            cause = exc
            while cause.__cause__ is not None:
                cause = cause.__cause__
            raise WorkflowError(f"{plugin}.{function} failed: {cause}") from exc
        return result.value

    async def run_chain(self, steps, first_input, name="chain", verbose=True):
        """Run steps in order, passing each output to the next step."""
        value = first_input
        for number, (plugin, function, argument) in enumerate(steps, start=1):
            value = await self.run_function(plugin, function, **{argument: value})
            self._save(value, f"{name}_step{number}_{function}")
            if verbose:
                self._show(number, function, value)
        return value

    def _save(self, value, stem):
        if isinstance(value, list):
            pd.DataFrame(value).to_csv(self.output_dir / f"{stem}.csv", index=False)
        else:
            (self.output_dir / f"{stem}.txt").write_text(str(value), encoding="utf-8")

    @staticmethod
    def _show(number, function, value):
        print(f"\n--- Step {number}: {function} ---")
        if isinstance(value, list):
            df = pd.DataFrame(value)
            print(f"Rows: {len(df)}")
            print(df.head().to_string(index=False) if value else "No rows")
        else:
            print(value)
