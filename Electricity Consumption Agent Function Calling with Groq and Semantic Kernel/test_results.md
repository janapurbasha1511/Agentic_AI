# Test Results

## Test 1: Single function

```
Query: I used 350 units. The rate is Rs 7.5 per unit. What is my bill?
Call: estimate_electricity_cost({"rate_per_unit":7.5,"units_kwh":350})
Result: {"units_kwh": 350.0, "energy_charge": 2625.0, "fixed_charge": 0.0, "total_cost_inr": 2625.0}
Answer: Your bill for 350 kWh at ₹7.5 per unit is ₹2,625.  

**Energy‑saving tip:**  
Use a smart power strip to cut standby power from devices that stay plugged in but are not in use. This can reduce your monthly consumption by a few percent.
```

## Test 2: Multiple functions

```
Query: A 2000 W geyser runs 1 hour a day for 30 days. Rate is Rs 8 per unit and last month it used 45 units. Give units, cost and comparison.
Call: calculate_energy_consumption({"appliances":[{"days":30,"hours_per_day":1,"name":"geyser","quantity":1,"watts":2000}]})
Result: {"breakdown": [{"name": "geyser", "kwh": 60.0}], "total_kwh": 60.0, "highest_consumer": "geyser"}
Call: estimate_electricity_cost({"rate_per_unit":8,"units_kwh":60})
Result: {"units_kwh": 60.0, "energy_charge": 480.0, "fixed_charge": 0.0, "total_cost_inr": 480.0}
Call: compare_usage({"current_units":60,"previous_units":45})
Result: {"previous_units": 45.0, "current_units": 60.0, "change_units": 15.0, "change_percent": 33.33, "trend": "increased"}
Answer: - **Units used this month:** 60 kWh  
- **Electricity cost:** ₹480 (₹8 × 60 kWh)  
- **Comparison with last month:** 15 kWh higher, a 33 % increase (trend: increased)

**Energy‑saving tip:** Use a timer or smart plug to run the geyser only when you need hot water, and consider insulating the water tank to reduce standby losses.
```

## Test 3: Invalid numerical input

```
Query: How much energy does a -100 W bulb use if it runs 30 hours a day for 10 days?
Call: calculate_energy_consumption({"appliances":[{"days":10,"hours_per_day":30,"name":"bulb","watts":-100}]})
Result: {"error": "bulb watts cannot be less than 0"}
Answer: I’m sorry, but the wattage you provided is negative. Power ratings must be a positive value. Could you please confirm the correct wattage of the bulb?
```

## Test 4: Missing information

```
Query: What will my AC cost me this month?
Call: none
Answer: I can help estimate the cost of running your AC for the month.  
To do that I’ll need a few details:

1. **Power rating of the AC** (in watts)  
2. **Average hours per day** the AC runs  
3. **Number of days** you expect to use it this month  
4. **Tariff rate** (rupees per kWh)  
5. (Optional) **Fixed monthly charge** if your electricity bill includes one  

Once you provide those, I’ll calculate the expected cost and give you a quick energy‑saving tip.
```

## Test 5: Out of scope

```
Query: Who won the last cricket world cup?
Call: none
Answer: I’m sorry, but I can’t help with that.
```
