"""Saltbush Coffee Roasters: monthly sales report.

Usage:  python run_report.py 2026-06

Built step by step in Chapter 30 of Pandas from Zero to Pro.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA = Path("data")
OUT = Path("output")
FY_FREQ = "Y-JUN"          # Australian financial year

def load():
    orders = pd.read_csv(DATA / "orders.csv",
                         parse_dates=["order_date"])
    lines = pd.read_csv(DATA / "order_lines.csv")
    products = pd.read_csv(DATA / "products.csv")
    return orders, lines, products


def validate(orders, lines, products):
    problems = []
    if not orders["order_id"].is_unique:
        problems.append("duplicate order_id in orders")
    if not lines["line_id"].is_unique:
        problems.append("duplicate line_id in lines")
    if not set(lines["order_id"]) <= set(orders["order_id"]):
        problems.append("order lines without an order")
    if not set(lines["product_id"]) <= set(products["product_id"]):
        problems.append("order lines with an unknown product")
    if lines["quantity"].le(0).any():
        problems.append("non-positive quantities")
    if problems:
        raise ValueError("Data checks failed: " + "; ".join(problems))

def build_sales(orders, lines, products):
    return (
        lines
        .merge(orders.query("status == 'Complete'"), on="order_id",
               validate="m:1")
        .merge(products[["product_id", "product_name", "category"]],
               on="product_id", how="left", validate="m:1")
        .assign(
            net=lambda d: d["quantity"] * d["unit_price"]
            * (1 - d["discount"]),
            month=lambda d: d["order_date"].dt.to_period("M"),
            fy=lambda d: d["order_date"].dt.to_period(FY_FREQ),
        )
    )

def month_vs_last_year(sales, month):
    ly = month - 12
    t = (sales[sales["month"].isin([month, ly])]
         .pivot_table(index="channel", columns="month", values="net",
                      aggfunc="sum", fill_value=0))
    t.columns = ["Last year", "This month"]
    t.loc["Total"] = t.sum()
    t["Change"] = t["This month"] / t["Last year"] - 1
    return t


def fytd(sales, month):
    fy = month.asfreq(FY_FREQ)
    this = sales[(sales["fy"] == fy) & (sales["month"] <= month)]
    last = sales[(sales["fy"] == fy - 1)
                 & (sales["month"] <= month - 12)]
    t = pd.DataFrame({
        "FYTD last year": last.groupby("channel")["net"].sum(),
        "FYTD this year": this.groupby("channel")["net"].sum(),
    })
    t.loc["Total"] = t.sum()
    t["Change"] = t["FYTD this year"] / t["FYTD last year"] - 1
    return t


def top_products(sales, month, n=10):
    m = sales[sales["month"] == month]
    return (m.groupby("product_name")
            .agg(Units=("quantity", "sum"), Revenue=("net", "sum"))
            .nlargest(n, "Revenue"))

def trend_chart(sales, month, path):
    start = month - 23
    m = (sales[sales["month"].between(start, month)]
         .groupby(["month", "channel"])["net"].sum()
         .unstack() / 1000)
    m.index = m.index.to_timestamp()
    fig, ax = plt.subplots(figsize=(7, 3.2))
    m.plot(ax=ax, linewidth=1.6)
    label = month.strftime("%b %Y")
    ax.set_title(f"Monthly net sales, 24 months to {label}",
                 loc="left", fontsize=10)
    ax.set_ylabel("$000")
    ax.set_xlabel("")
    ax.legend(frameon=False, title=None)
    ax.grid(axis="y", alpha=0.3)
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)

def write_workbook(path, month, tables, chart_path):
    with pd.ExcelWriter(path, engine="xlsxwriter") as xl:
        wb = xl.book
        title = wb.add_format({"bold": True, "font_size": 14})
        money = wb.add_format({"num_format": "$#,##0"})
        pct = wb.add_format({"num_format": "+0.0%;-0.0%;0.0%"})
        count = wb.add_format({"num_format": "#,##0"})
        ws = wb.add_worksheet("Report")
        xl.sheets["Report"] = ws
        label = month.strftime("%B %Y")
        ws.write("A1", f"Saltbush monthly report: {label}", title)
        row = 2
        for name, t in tables.items():
            ws.write(row, 0, name, wb.add_format({"bold": True}))
            t.to_excel(xl, sheet_name="Report", startrow=row + 1)
            if "Units" in t.columns:   # units aren't dollars
                for i, v in enumerate(t["Units"], start=row + 2):
                    ws.write_number(i, 1, v, count)
            row += len(t) + 4
        ws.set_column("A:A", 26)
        ws.set_column("B:C", 15, money)
        ws.set_column("D:D", 10, pct)
        ws.insert_image(2, 6, str(chart_path), {"x_scale": 0.5,
                                                "y_scale": 0.5})

def run(month_text):
    month = pd.Period(month_text, freq="M")
    orders, lines, products = load()
    validate(orders, lines, products)
    sales = build_sales(orders, lines, products)
    if month not in set(sales["month"]):
        raise ValueError(f"No sales data for {month}")

    label = month.strftime("%B %Y")
    tables = {
        f"{label} vs same month last year":
            month_vs_last_year(sales, month),
        "Financial year to date": fytd(sales, month),
        f"Top products, {label}": top_products(sales, month),
    }
    OUT.mkdir(exist_ok=True)
    chart_path = OUT / f"trend_{month}.png"
    trend_chart(sales, month, chart_path)
    xlsx_path = OUT / f"saltbush_report_{month}.xlsx"
    write_workbook(xlsx_path, month, tables, chart_path)

    total = tables[list(tables)[0]].loc["Total"]
    print(f"Report written: {xlsx_path}")
    print(f"{label} total ${total['This month']:,.0f}, "
          f"{total['Change']:+.1%} on last year")
    return tables


import argparse

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Monthly report")
    parser.add_argument("month", help="Report month, e.g. 2026-06")
    args = parser.parse_args()
    run(args.month)
