from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW_WORKBOOK = ROOT / "data/raw/sample_superstore.xls"
PROCESSED_DIR = ROOT / "data/processed"


def clean_column_name(column: str) -> str:
    return (
        column.strip()
        .lower()
        .replace("/", "_")
        .replace("-", "_")
        .replace(" ", "_")
    )


def read_sheet(sheet_name: str) -> pd.DataFrame:
    df = pd.read_excel(RAW_WORKBOOK, sheet_name=sheet_name)
    df.columns = [clean_column_name(column) for column in df.columns]
    return df


def assign_discount_bucket(discount: float) -> str:
    if discount == 0:
        return "No Discount"
    if discount <= 0.20:
        return "Low Discount"
    if discount <= 0.50:
        return "Medium Discount"
    return "High Discount"


def aggregate_summary(df: pd.DataFrame, group_columns: list[str]) -> pd.DataFrame:
    summary = (
        df.groupby(group_columns, dropna=False)
        .agg(
            order_lines=("order_id", "size"),
            sales=("sales", "sum"),
            profit=("profit", "sum"),
            quantity=("quantity", "sum"),
            order_count=("order_id", "nunique"),
            customer_count=("customer_id", "nunique"),
            returned_lines=("returned", "sum"),
            avg_shipping_days=("shipping_days", "mean"),
        )
        .reset_index()
    )
    summary["profit_margin"] = summary["profit"] / summary["sales"]
    summary["line_return_rate"] = summary["returned_lines"] / summary["order_lines"]
    return summary


def build_orders() -> tuple[pd.DataFrame, list[str]]:
    orders = read_sheet("Orders")
    returns = read_sheet("Returns")
    people = read_sheet("People")

    if not orders["row_id"].is_unique or orders.empty:
        raise ValueError("Expected one distinct row ID per order line")
    if returns["order_id"].duplicated().any() or not returns["returned"].eq("Yes").all():
        raise ValueError("Expected one positive flag per returned order")
    if not returns["order_id"].isin(orders["order_id"]).all():
        raise ValueError("Returns include unknown orders")

    orders["order_date"] = pd.to_datetime(orders["order_date"], errors="raise")
    orders["ship_date"] = pd.to_datetime(orders["ship_date"], errors="raise")
    postal = orders["postal_code"].astype("string")
    us = orders["country_region"].eq("United States")
    orders["postal_code"] = postal.mask(us, postal.str.zfill(5))
    orders["returned"] = orders["order_id"].isin(returns["order_id"]).astype(int)
    orders = orders.merge(people[["region", "regional_manager"]], on="region",
                          how="left", validate="many_to_one")
    if orders.isna().any().any():
        raise ValueError(f"Missing values in {orders.columns[orders.isna().any()].tolist()}")
    if (orders["ship_date"] < orders["order_date"]).any() or (orders["sales"] <= 0).any():
        raise ValueError("Check shipment dates and nonpositive sales")

    orders["shipping_days"] = (orders["ship_date"] - orders["order_date"]).dt.days
    orders["order_year"] = orders["order_date"].dt.year
    orders["order_month"] = orders["order_date"].dt.to_period("M").astype(str)
    orders["profit_margin"] = orders["profit"] / orders["sales"]
    orders["discount_bucket"] = orders["discount"].apply(assign_discount_bucket)

    product_names = orders.groupby("product_id")["product_name"].nunique()
    customers = orders.groupby("order_id")["customer_id"].nunique()
    notes = [
        f"Product IDs with multiple names: {product_names.gt(1).sum():,}",
        f"Order IDs with multiple customers: {customers.gt(1).sum():,}",
        f"Repeated order/product pairs: {orders.duplicated(['order_id', 'product_id']).sum():,}",
        f"Negative-profit lines: {orders['profit'].lt(0).sum():,}",
    ]
    return orders, notes


def build_summary_tables(orders: pd.DataFrame) -> dict[str, pd.DataFrame]:
    total_sales = orders["sales"].sum()
    summary_kpis = pd.DataFrame(
        [
            {
                "total_sales": total_sales,
                "total_profit": orders["profit"].sum(),
                "profit_margin": orders["profit"].sum() / total_sales,
                "total_quantity": orders["quantity"].sum(),
                "order_count": orders["order_id"].nunique(),
                "customer_count": orders["customer_id"].nunique(),
                "returned_orders": orders.loc[orders["returned"].eq(1), "order_id"].nunique(),
                "returned_lines": orders["returned"].sum(),
                "order_return_rate": orders.loc[orders["returned"].eq(1), "order_id"].nunique()
                / orders["order_id"].nunique(),
                "avg_shipping_days": orders["shipping_days"].mean(),
            }
        ]
    )

    summary_returns = aggregate_summary(orders, ["returned"])
    summary_returns["return_status"] = summary_returns["returned"].map(
        {0: "Not Returned", 1: "Returned"}
    )
    summary_returns = summary_returns[
        ["return_status"]
        + [column for column in summary_returns.columns if column not in {"return_status", "returned"}]
    ]

    return {
        "summary_kpis.csv": summary_kpis,
        "summary_by_month.csv": aggregate_summary(orders, ["order_month"]),
        "summary_by_category.csv": aggregate_summary(orders, ["category"]),
        "summary_by_subcategory.csv": aggregate_summary(orders, ["category", "sub_category"]),
        "summary_by_region.csv": aggregate_summary(orders, ["region", "regional_manager"]),
        "summary_by_state.csv": aggregate_summary(orders, ["state_province", "region"]),
        "summary_by_segment.csv": aggregate_summary(orders, ["segment"]),
        "summary_by_discount_bucket.csv": aggregate_summary(orders, ["discount_bucket"]),
        "summary_returns.csv": summary_returns,
    }


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    orders, notes = build_orders()
    outputs = {"superstore_cleaned.csv": orders, **build_summary_tables(orders)}
    for file_name, df in outputs.items():
        df.to_csv(PROCESSED_DIR / file_name, index=False)
    print(f"Wrote {len(outputs)} CSVs from {len(orders):,} order lines")
    for note in notes:
        print(note)


if __name__ == "__main__":
    main()
