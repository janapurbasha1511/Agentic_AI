# Learning Reflection (draft: rewrite in your own words before submitting)

**1. Why this application?**
Order data from delivery businesses is messy, and cleaning it before reporting is a realistic data science task with clear sequential steps.
_Add your own reason._

**2. What is the role of Semantic Kernel?**
It registers my Python functions as named plugins and runs them through one `Kernel.invoke` interface. No LLM is used; here it is only the orchestration layer.

**3. What functions did you develop, and how are they connected?**
`load_data → clean_data → calculate_revenue → generate_summary`, plus a second chain ending in `detect_outliers`. Each function's return value is the next one's argument.

**4. How does the service wrapper manage execution?**
It reads a list of steps, invokes each through the kernel, passes the result forward, saves each intermediate output and converts failures into one `WorkflowError`.

**5. How does function chaining improve processing and automation?**
The steps always run in the same order with no manual copying, each can still be tested alone, and chains can share steps.

**6. What challenges did you face?**
- Semantic Kernel could not build a schema for `pd.DataFrame` hints (`NameError: name 'Any' is not defined`). Passing lists of dictionaries fixed it.
- The kernel wraps exceptions, so the wrapper follows `__cause__` to show the original message.

_Add what you ran into while setting up and running it._

**7. How would you extend it?**
Add a demand forecasting step per item, a rejected-rows report, a FastAPI endpoint (reusing Lab 3), and optionally a local Ollama model to explain the summary in plain language.
