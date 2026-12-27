"""Exercise solutions for Pandas from Zero to Pro (Appendix C).

Run from the companion folder:  python solutions/exercise_solutions.py
Chapter 14's solution reads output/june_export_clean.csv, which the
Chapter 14 notebook creates.
"""
import os, sys
if os.path.basename(os.getcwd()) == "solutions":
    os.chdir("..")
sys.path.insert(0, os.getcwd())


# ------------------------------------------------------------
# Chapter 4: customers
# ------------------------------------------------------------
print("\n== Chapter 4: customers ==")
import numpy as np
import pandas as pd

customers = pd.read_csv("data/customers.csv")
print(customers["segment"].value_counts(), customers["subscriber"].sum())

# ------------------------------------------------------------
# Chapter 6: cancelled and refunded orders
# ------------------------------------------------------------
print("\n== Chapter 6: cancelled and refunded orders ==")
orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
bad = orders[orders["status"].isin(["Cancelled", "Refunded"])]
print(bad.groupby("channel")["status"].value_counts().unstack())

# ------------------------------------------------------------
# Chapter 8: newest customers
# ------------------------------------------------------------
print("\n== Chapter 8: newest customers ==")
customers = pd.read_csv("data/customers.csv",
                        parse_dates=["signup_date"])
print(customers.nlargest(10, "signup_date")[
    ["customer_name", "suburb", "signup_date"]
])

# ------------------------------------------------------------
# Chapter 14: customers by state
# ------------------------------------------------------------
print("\n== Chapter 14: customers by state ==")
clean = pd.read_csv("output/june_export_clean.csv")
by_state = clean.groupby("state")["customer"].nunique()
print(by_state.sort_values(ascending=False))
print(clean["customer"].isna().sum(), clean["customer"].nunique(), \
    clean["customer"].nunique(dropna=False))

# ------------------------------------------------------------
# Chapter 15: café growth
# ------------------------------------------------------------
print("\n== Chapter 15: café growth ==")
from saltbush import load_sales

sales = load_sales()
sales["fy"] = sales["order_date"].dt.to_period("Y-JUN")
cafe = sales[sales["channel"] == "Cafe"]
t = cafe.groupby(["store", "fy"]).agg(
    orders=("order_id", "nunique"), revenue=("net", "sum")
)
t["avg_order"] = t["revenue"] / t["orders"]
print(t.round(1))
rev = t["revenue"].unstack("store")
print(rev.pct_change().round(3))

# ------------------------------------------------------------
# Chapter 16: wholesale customers' first 90 days
# ------------------------------------------------------------
print("\n== Chapter 16: wholesale customers' first 90 days ==")
w = sales[sales["channel"] == "Wholesale"].copy()
w["first"] = w.groupby("customer_id")["order_date"].transform("min")
w["early"] = w["order_date"] < w["first"] + pd.Timedelta(days=90)
res = w.groupby("customer_id").agg(
    first_order=("first", "min"),
    total=("net", "sum"),
    early=("net", lambda s: s[w.loc[s.index, "early"]].sum()),
)
res["early_share"] = res["early"] / res["total"]
res["early_share"] = res["early_share"].round(3)
print(res.sort_values("first_order").head(5))

# ------------------------------------------------------------
# Chapter 17: attaching segment and state
# ------------------------------------------------------------
print("\n== Chapter 17: attaching segment and state ==")
cust = pd.read_csv("data/customers.csv")[
    ["customer_id", "segment", "state"]
]
chk = sales.merge(cust, on="customer_id", how="left",
                  validate="m:1", indicator=True)
print(pd.crosstab(chk["channel"], chk["_merge"]))

# ------------------------------------------------------------
# Chapter 23: margins by category
# ------------------------------------------------------------
print("\n== Chapter 23: margins by category ==")
costs = pd.read_csv("data/cost_history.csv",
                    parse_dates=["effective_from"])
s = pd.merge_asof(
    sales.sort_values("order_date"),
    costs.sort_values("effective_from"),
    left_on="order_date", right_on="effective_from", by="product_id",
)
s["cost"] = s["quantity"] * s["unit_cost"]
g = s.groupby(["category", "fy"])[["net", "cost"]].sum()
margin = (1 - g["cost"] / g["net"]).unstack("fy")
print(margin.round(3))

# ------------------------------------------------------------
# Chapter 30: café table and a completeness check
# ------------------------------------------------------------
print("\n== Chapter 30: café table and a completeness check ==")
# Chapter 30 extension (add to run_report.py):
# def cafe_stores(sales, month):
#     m = sales[(sales["channel"] == "Cafe")
#               & sales["month"].isin([month, month - 12])]
#     t = m.pivot_table(index="store", columns="month", values="net",
#                       aggfunc="sum", fill_value=0)
#     t.columns = ["Last year", "This month"]
#     t["Change"] = t["This month"] / t["Last year"] - 1
#     return t
# 
# # inside run(), after building sales:
# by_month = sales.groupby("month")["net"].sum()
# if by_month.get(month, 0) < 0.5 * by_month.get(month - 1, 0):
#     raise ValueError(f"{month} sales are under half of the month "
#                      "before; the data may be incomplete")
