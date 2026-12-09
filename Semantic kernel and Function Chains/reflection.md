# Learning Reflection

**1. Why did I choose this application?**
Grocery delivery order data can easily contain duplicates, blank values, wrong data types and inconsistent area names. These must be fixed before any report can be trusted. The task also breaks naturally into ordered steps, which makes it a good fit for function chaining. I used synthetic data, so the results demonstrate the workflow and are not real business findings.

**2. What is the role of Semantic Kernel?**
Semantic Kernel is the orchestration layer of the project. My Python functions are registered as named plugins (`data` and `analysis`) and are all run through the same `Kernel.invoke` method. The project does not use an LLM, so every step is a native function and the same input always gives the same result.

**3. What functions did I develop, and how are they connected?**
- `load_data` reads the CSV file and checks the file, columns and rows.
- `clean_data` standardises area names, removes duplicates and invalid rows, and fills missing delivery times with the median.
- `calculate_revenue` multiplies quantity by unit price.
- `generate_summary` reports revenue, delivery time and the top item.
- `detect_outliers` flags unusual orders using the 1.5 x IQR rule.

The main chain is `load_data → clean_data → calculate_revenue → generate_summary`. A second chain shares the first three steps and ends with `detect_outliers`. Each function's return value becomes the next function's input.

**4. How does the service wrapper manage execution?**
The `GroceryService` class creates the kernel and registers both plugins. Each chain is defined as a list of steps. The wrapper invokes the steps in order, passes each result forward, prints and saves each intermediate output, and converts any failure into a readable `WorkflowError`.

**5. How does function chaining improve processing and automation?**
The steps always run in the same order without manual copying of data. Each function can still be tested on its own, and different chains can reuse the same steps. A new chain only needs a new list of steps, not new execution code.

**6. What challenges did I face?**
- Semantic Kernel could not build a parameter schema from `pd.DataFrame` type hints and raised `NameError: name 'Any' is not defined`. I solved this by passing lists of dictionaries between steps and converting them to DataFrames inside each function.
- Semantic Kernel wraps exceptions, which hid the actual cause of a failure. The wrapper follows `__cause__` to show the original error message.

**7. How would I extend it?**
I would add a demand forecasting step for each item and a report listing rejected rows with reasons. I would also expose the chains through a FastAPI endpoint, and optionally use a local Ollama model to explain the summary in plain language.
