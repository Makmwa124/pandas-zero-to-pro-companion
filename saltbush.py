"""Helpers for loading the Saltbush Coffee Roasters data.

Used from Chapter 15 onwards. Chapter 17 explains how load_sales()
is built, one merge at a time.
"""
import pandas as pd

DATA = "data/"


def load_tables():
    """Return the four main tables, with dates parsed."""
    orders = pd.read_csv(DATA + "orders.csv", parse_dates=["order_date"])
    lines = pd.read_csv(DATA + "order_lines.csv")
    products = pd.read_csv(DATA + "products.csv")
    customers = pd.read_csv(
        DATA + "customers.csv", parse_dates=["signup_date"]
    )
    return orders, lines, products, customers


def load_sales(complete_only=True):
    """One row per order line, with order and product details and net sales.

    By default only completed orders are kept (cancelled and refunded
    orders are removed).
    """
    orders, lines, products, _ = load_tables()
    if complete_only:
        orders = orders[orders["status"] == "Complete"]
    sales = (
        lines.merge(orders, on="order_id", how="inner", validate="m:1")
        .merge(products[["product_id", "product_name", "category"]],
               on="product_id", how="left", validate="m:1")
    )
    sales["net"] = (
        sales["quantity"] * sales["unit_price"] * (1 - sales["discount"])
    )
    cols = ["order_id", "order_date", "customer_id", "channel", "store",
            "line_id", "product_id", "product_name", "category",
            "quantity", "unit_price", "discount", "net"]
    return sales[cols].sort_values("line_id").reset_index(drop=True)
