from pathlib import Path

import pandas as pd


RAW_WORKBOOK = Path(__file__).resolve().parents[1] / "data/raw/sample_superstore.xls"


def main() -> None:
    workbook = pd.ExcelFile(RAW_WORKBOOK)
    print(f"Workbook: {RAW_WORKBOOK}")
    print(f"Sheets: {workbook.sheet_names}")

    for sheet_name in workbook.sheet_names:
        df = pd.read_excel(RAW_WORKBOOK, sheet_name=sheet_name)
        print(f"\n[{sheet_name}]")
        print(f"Rows: {len(df):,}")
        print(f"Columns: {len(df.columns):,}")
        print("Column dtypes:")
        for column, dtype in df.dtypes.items():
            missing = int(df[column].isna().sum())
            unique = int(df[column].nunique(dropna=True))
            print(f"  - {column}: {dtype} | missing={missing:,} | unique={unique:,}")
        print(f"Duplicate rows: {int(df.duplicated().sum()):,}")


if __name__ == "__main__":
    main()
