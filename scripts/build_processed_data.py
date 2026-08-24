from pathlib import Path

import pandas as pd


RAW_WORKBOOK = Path("data/raw/sample_superstore.xls")
PROCESSED_DIR = Path("data/processed")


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

    data_quality_issues = []

    orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce")
    orders["ship_date"] = pd.to_datetime(orders["ship_date"], errors="coerce")
    orders["postal_code"] = orders["postal_code"].astype(str)

    returns = returns[["order_id", "returned"]].drop_duplicates("order_id")
    returns["returned"] = returns["returned"].eq("Yes").astype(int)

    people = people[["region", "regional_manager"]].drop_duplicates("region")

    orders = orders.merge(returns, on="order_id", how="left")
    orders["returned"] = orders["returned"].fillna(0).astype(int)

    orders = orders.merge(people, on="region", how="left")

    orders["shipping_days"] = (orders["ship_date"] - orders["order_date"]).dt.days
    orders["order_year"] = orders["order_date"].dt.year
    orders["order_month"] = orders["order_date"].dt.to_period("M").astype(str)
    orders["profit_margin"] = orders["profit"] / orders["sales"]
    orders["discount_bucket"] = orders["discount"].apply(assign_discount_bucket)

    if orders.isna().sum().sum() > 0:
        missing_columns = orders.columns[orders.isna().any()].tolist()
        data_quality_issues.append(f"Missing values after processing in: {missing_columns}")
    if orders.duplicated().sum() > 0:
        data_quality_issues.append(f"Duplicate cleaned rows: {int(orders.duplicated().sum())}")
    if orders["row_id"].duplicated().sum() > 0:
        data_quality_issues.append(f"Duplicate row_id values: {int(orders['row_id'].duplicated().sum())}")
    if (orders["shipping_days"] < 0).sum() > 0:
        data_quality_issues.append(
            f"Rows with ship_date before order_date: {int((orders['shipping_days'] < 0).sum())}"
        )
    if (orders["sales"] <= 0).sum() > 0:
        data_quality_issues.append(f"Rows with non-positive sales: {int((orders['sales'] <= 0).sum())}")
    if orders["regional_manager"].isna().sum() > 0:
        data_quality_issues.append(
            f"Rows without regional_manager match: {int(orders['regional_manager'].isna().sum())}"
        )
    if orders.duplicated(["order_id", "product_id"]).sum() > 0:
        data_quality_issues.append(
            "Repeated order_id/product_id combinations: "
            f"{int(orders.duplicated(['order_id', 'product_id']).sum())}"
        )
    if (orders["profit"] < 0).sum() > 0:
        data_quality_issues.append(f"Negative-profit order lines: {int((orders['profit'] < 0).sum())}")

    return orders, data_quality_issues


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

    orders, data_quality_issues = build_orders()
    outputs = {"superstore_cleaned.csv": orders}
    outputs.update(build_summary_tables(orders))

    for file_name, df in outputs.items():
        df.to_csv(PROCESSED_DIR / file_name, index=False)

    print(f"Wrote {len(outputs)} CSV files to {PROCESSED_DIR}")
    print(f"Rows in superstore_cleaned.csv: {len(orders):,}")
    print("Output files:")
    for file_name in outputs:
        print(f"  - {PROCESSED_DIR / file_name}")
    print("Data quality issues:")
    if data_quality_issues:
        for issue in data_quality_issues:
            print(f"  - {issue}")
    else:
        print("  - None found")


if __name__ == "__main__":
    main()
