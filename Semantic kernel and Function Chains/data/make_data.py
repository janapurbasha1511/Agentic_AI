import random, csv
from pathlib import Path
random.seed(42)
items = {"Rice 5kg":320,"Atta 5kg":260,"Milk 1L":66,"Eggs 12":90,"Mustard Oil 1L":180,"Potato 1kg":30,"Onion 1kg":45,"Tea 500g":240}
cat = {"Rice 5kg":"Staples","Atta 5kg":"Staples","Milk 1L":"Dairy","Eggs 12":"Dairy","Mustard Oil 1L":"Staples","Potato 1kg":"Vegetables","Onion 1kg":"Vegetables","Tea 500g":"Beverages"}
areas = ["Salt Lake","Behala","Garia","New Town","Dum Dum"]
rows = []
for i in range(1, 201):
    item = random.choice(list(items))
    rows.append([f"ORD{i:04d}", f"2026-11-{random.randint(1,30):02d}", random.choice(areas), item, cat[item],
                 random.randint(1,5), items[item], random.randint(18,60)])
# deliberately dirty records so cleaning has something to do
for r in random.sample(rows, 8): r[5] = ""
for r in random.sample(rows, 8): r[7] = ""
for r in random.sample(rows, 5): r[2] = "  " + r[2].lower() + " "
for r in random.sample(rows, 3): r[5] = -2
for r in random.sample(rows, 2): r[6] = "abc"
rows += [list(r) for r in random.sample(rows, 4)]
with open(Path(__file__).with_name("grocery_orders.csv"),"w",newline="") as f:
    w = csv.writer(f)
    w.writerow(["order_id","order_date","area","item","category","quantity","unit_price","delivery_minutes"])
    w.writerows(rows)
