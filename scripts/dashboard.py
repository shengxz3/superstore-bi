import argparse
from contextlib import closing
from pathlib import Path
import sqlite3

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, MaxNLocator
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data/processed/superstore.db"
INK, MUTED, RULE = "#172E40", "#506578", "#D8E1E6"
TEAL, RUST, PALE = "#007A70", "#B5452D", "#BCDCD8"
BANDS = {"No Discount": "None", "Low Discount": ">0% to 20%",
         "Medium Discount": ">20% to 50%", "High Discount": "Over 50%"}


def load():
    with closing(sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True)) as db:
        return pd.read_sql_query("""
            SELECT f.order_id, f.sales, f.profit, f.discount_bucket, f.returned,
                   f.shipping_days, d.full_date, p.category, l.region, s.ship_mode
            FROM fact_orders f
            JOIN dim_date d ON f.order_date_key = d.date_key
            JOIN dim_product p USING (product_key)
            JOIN dim_location l USING (location_key)
            JOIN dim_shipping s USING (shipping_key)
        """, db, parse_dates=["full_date"])


def summarize(frame):
    orders = frame.order_id.nunique()
    returns = frame.loc[frame.returned.eq(1), "order_id"].nunique()
    sales, profit = frame.sales.sum(), frame.profit.sum()
    quarters = frame.groupby(frame.full_date.dt.to_period("Q")).sales.sum()
    quarters = quarters.reindex(pd.period_range(quarters.index.min(), quarters.index.max(), freq="Q"))
    categories = frame.groupby("category")[["sales", "profit"]].sum().sort_values("profit", ascending=False)
    categories["margin"] = categories.profit / categories.sales
    bands = frame.groupby("discount_bucket").profit.sum().reindex(BANDS)
    shipping = frame.groupby("ship_mode").agg(
        orders=("order_id", "nunique"), days=("shipping_days", "mean")
    ).sort_values("days")
    returned = frame[frame.returned.eq(1)].groupby("ship_mode").order_id.nunique()
    shipping["rate"] = returned.reindex(shipping.index, fill_value=0) / shipping.orders
    return (sales, profit, profit / sales, orders, returns / orders), quarters, categories, bands, shipping


def money(value):
    return ("−" if value < 0 else "") + f"${abs(value):,.0f}"


def draw(fig, data, region):
    frame = data if region == "All" else data[data.region.eq(region)]
    kpi, quarters, categories, bands, shipping = summarize(frame)
    fig.clear()

    def label(x, y, text, size=11, color=INK, bold=False, align="left"):
        fig.text(x, y, text, fontsize=size, color=color, ha=align, va="center",
                 weight="bold" if bold else "normal", parse_math=False)

    def rule(y, start=0.045, stop=0.955):
        fig.add_artist(Line2D([start, stop], [y, y], transform=fig.transFigure, lw=0.8, color=RULE))

    def table(y, headers, rows):
        points = [0.565, 0.783, 0.875, 0.955]
        for i, row in enumerate([headers] + rows):
            for j, value in enumerate(row):
                color = MUTED if i == 0 else RUST if value.startswith(("−", "-")) else INK
                label(points[j], y - i * 0.052, value, 10 if i == 0 else 11,
                      color, i > 0 and j == 3, "right" if j else "left")
            rule(y - i * 0.052 - 0.025, points[0], points[-1])

    scope = "All regions" if region == "All" else region
    label(0.045, 0.94, "Superstore performance", 24, bold=True)
    label(0.955, 0.94, f"{scope}    /    {quarters.index[0].year}–{quarters.index[-1].year}", 13, TEAL, True, "right")
    rule(0.89)
    values = [money(kpi[0]), money(kpi[1]), f"{kpi[2]:.2%}", f"{kpi[3]:,}", f"{kpi[4]:.2%}"]
    for x, title, value in zip([0.045, 0.269, 0.46, 0.634, 0.79],
                               ["Sales", "Profit", "Profit margin", "Orders", "Order return rate"], values):
        label(x, 0.848, title, 11, MUTED)
        label(x, 0.795, value, 20, bold=True)
    rule(0.748)

    label(0.045, 0.691, "Quarterly sales", 14, bold=True)
    ax = fig.add_axes([0.101, 0.455, 0.404, 0.19])
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=RULE, lw=0.7)
    ax.bar(range(len(quarters)), quarters, color=[TEAL if q.quarter == 4 else PALE for q in quarters.index])
    years = quarters.index.year.unique()
    centers = [sum(i for i, q in enumerate(quarters.index) if q.year == year) /
               (quarters.index.year == year).sum() for year in years]
    ax.set_xticks(centers, years)
    ax.yaxis.set_major_locator(MaxNLocator(4))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda n, _: f"${n/1000:,.0f}k"))
    ax.tick_params(length=0, colors=MUTED, labelsize=10, pad=6)
    ax.spines[:].set_visible(False)
    ax.margins(x=0.02)
    label(0.505, 0.69, "Q4 in dark teal", 10, TEAL, align="right")

    label(0.565, 0.691, "Product profitability", 14, bold=True)
    table(0.622, ["Category", "Sales", "Profit", "Margin"],
          [[name, money(row.sales), money(row.profit), f"{row.margin:.2%}"]
           for name, row in categories.iterrows()])

    rule(0.382)
    label(0.045, 0.33, "Profit by line discount", 14, bold=True)
    ax = fig.add_axes([0.155, 0.095, 0.352, 0.197])
    bars = ax.barh(list(BANDS.values()), bands, height=0.54,
                   color=[TEAL if x >= 0 else RUST for x in bands])
    ax.axvline(0, lw=0.8, color=MUTED)
    ax.bar_label(bars, labels=[money(x) if pd.notna(x) else "" for x in bands], padding=4, fontsize=10, color=INK)
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.tick_params(length=0, labelsize=10, colors=MUTED)
    ax.spines[:].set_visible(False)
    ax.margins(x=0.29)

    label(0.565, 0.33, "Shipping and returns", 14, bold=True)
    table(0.277, ["Ship mode", "Orders", "Avg days", "Return rate"],
          [[name, f"{row.orders:,.0f}", f"{row.days:.2f}", f"{row.rate:.2%}"]
           for name, row in shipping.iterrows()])
    label(0.045, 0.027, f"Sample Superstore   /   {len(frame):,} order lines   /   USD", 9, MUTED)
    label(0.955, 0.027, "Shipping days are line averages. Return rates use distinct orders.", 9, MUTED, align="right")


def export(data, region):
    fig = plt.figure(figsize=(13.6, 8.2), facecolor="white")
    draw(fig, data, region)
    name = "overview" if region == "All" else region.lower()
    target = ROOT / "dashboard" / f"{name}.png"
    target.parent.mkdir(exist_ok=True)
    fig.savefig(target, dpi=140)
    plt.close(fig)
    print(f"Saved {target.relative_to(ROOT)}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--region", default="All", choices=["All", "Central", "East", "South", "West"])
    parser.add_argument("--show", action="store_true", help="Use left/right arrows to switch regions")
    args = parser.parse_args()
    data = load()
    if not args.show:
        export(data, args.region)
        return
    fig = plt.figure(figsize=(13.6, 8.2), facecolor="white")
    draw(fig, data, args.region)
    regions = ["All", *sorted(data.region.unique())]
    index = regions.index(args.region)

    def switch(event):
        nonlocal index
        if event.key in ("left", "right", "0"):
            index = 0 if event.key == "0" else (index + (1 if event.key == "right" else -1)) % len(regions)
            draw(fig, data, regions[index])
            fig.canvas.draw_idle()

    fig.canvas.manager.set_window_title("Superstore | Left / right to switch regions, 0 to reset")
    fig.canvas.mpl_connect("key_press_event", switch)
    plt.show()
    plt.close(fig)


if __name__ == "__main__":
    main()
