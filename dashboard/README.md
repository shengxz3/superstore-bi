# Tableau Dashboard Build Plan

This plan uses the CSV outputs in `data/processed/`. Use `superstore_cleaned.csv` as the main detail table and the summary CSVs for faster pre-aggregated views where useful.

## Dashboard 1: Executive Overview

Business questions:

- How much sales and profit did the business generate?
- What is the overall profit margin?
- How many orders and customers are represented?
- How are sales and profit trending over time?
- Which regions are driving business performance?

KPI cards:

| KPI | Source | Field / Formula |
|---|---|---|
| Total Sales | `summary_kpis.csv` | `total_sales` |
| Total Profit | `summary_kpis.csv` | `total_profit` |
| Profit Margin | `summary_kpis.csv` | `profit_margin` |
| Orders | `summary_kpis.csv` | `order_count` |
| Customers | `summary_kpis.csv` | `customer_count` |
| Returned Order Rate | `summary_kpis.csv` | `order_return_rate` |
| Avg Shipping Days | `summary_kpis.csv` | `avg_shipping_days` |

Charts:

- Monthly sales and profit line chart using `summary_by_month.csv`.
- Region profit bar chart using `summary_by_region.csv`.
- State/province profit map or filled map using `summary_by_state.csv`.
- Segment sales and profit bar chart using `summary_by_segment.csv`.

Layout:

- Top row: KPI cards.
- Middle row: monthly trend across the full width.
- Bottom row: region bar chart, state map, and segment chart.

## Dashboard 2: Product Profitability

Business questions:

- Which categories and sub-categories create the most profit?
- Which product groups sell well but produce weak margins?
- Which sub-categories are loss-making?

Charts:

- Category sales, profit, and profit margin using `summary_by_category.csv`.
- Sub-category profit ranking using `summary_by_subcategory.csv`.
- Sales versus profit scatterplot by sub-category using `summary_by_subcategory.csv`.
- Bottom sub-categories by profit table, sorted ascending by `profit`.

Recommended callouts:

- Technology has the highest category profit at $146,543.38.
- Furniture has the weakest category margin at 2.61%.
- Tables are the worst sub-category by profit at -$17,753.21.
- Copiers are the strongest sub-category by profit at $56,093.94.

Layout:

- Left: category comparison.
- Center: sub-category profit ranking.
- Right: sales versus margin scatterplot.
- Bottom: loss-making sub-category table.

## Dashboard 3: Discount and Margin Analysis

Business questions:

- How does discounting affect profitability?
- At what discount level does margin become negative?
- Which discount buckets should management investigate?

Charts:

- Profit margin by discount bucket using `summary_by_discount_bucket.csv`.
- Sales and profit by discount bucket using a dual-axis or side-by-side bar chart.
- Order-line volume by discount bucket.
- Optional detail table from `superstore_cleaned.csv` filtered to negative-profit rows.

Recommended callouts:

- No Discount has a 29.56% margin and $326,718.59 profit.
- Low Discount remains profitable with an 11.86% margin.
- Medium Discount has a -19.67% margin.
- High Discount has a -118.71% margin and -$77,030.19 profit.

Layout:

- Top: profit margin by discount bucket.
- Middle: sales and profit by discount bucket.
- Bottom: negative-profit detail table with category, sub-category, state/province, discount bucket, sales, and profit.

## Dashboard 4: Returns and Operations

Business questions:

- What is the return rate?
- Which regions and product groups have the highest return rates?
- Do returned orders materially affect profit?
- How long does shipping take by ship mode?

Charts:

- Returned versus not-returned sales and profit using `summary_returns.csv`.
- Return rate by region using `summary_by_region.csv`.
- Return rate by category and sub-category using `summary_by_category.csv` and `summary_by_subcategory.csv`.
- Shipping days by ship mode using `superstore_cleaned.csv`.
- Monthly returned lines trend using `summary_by_month.csv`.

Recommended callouts:

- Returned order rate is 5.79%.
- Returned lines total 800 and represent $180,504.28 in sales.
- West has the highest line return rate at 15.06%.
- Technology has the highest category line return rate at 8.36%.
- Machines have the highest sub-category line return rate at 11.11%.
- Average shipping days are 3.96 overall. Same Day averages 0.04 days and Standard Class averages 5.00 days.

Layout:

- Top row: return KPI cards.
- Middle row: return rate by region and category.
- Bottom row: shipping days by ship mode and monthly returned line trend.

## Global Filters

Use these filters from `superstore_cleaned.csv`:

- `order_date` or `order_month`
- `region`
- `state_province`
- `segment`
- `category`
- `sub_category`
- `ship_mode`
- `discount_bucket`
- `returned`
- `regional_manager`

## Tableau Calculated Fields

If using `superstore_cleaned.csv`, create:

```text
Profit Margin = SUM([profit]) / SUM([sales])
```

```text
Line Return Rate = SUM([returned]) / COUNT([order_id])
```

```text
Returned Order Count = COUNTD(IF [returned] = 1 THEN [order_id] END)
```

```text
Returned Order Rate = [Returned Order Count] / COUNTD([order_id])
```

```text
Average Shipping Days = AVG([shipping_days])
```

```text
Negative Profit Flag = IF [profit] < 0 THEN "Negative Profit" ELSE "Profitable" END
```

```text
Sales Per Order = SUM([sales]) / COUNTD([order_id])
```

`discount_bucket` is already created in the processing pipeline. Recreate it in Tableau only if building directly from the raw Excel workbook.

## Data Source Guidance

- Use `superstore_cleaned.csv` for interactive filters, row-level drilldowns, shipping mode analysis, and custom calculations.
- Use summary CSVs for high-level dashboard sheets when performance or simplicity matters.
- Use consistent number formats: currency for sales/profit, percentage for margin and return rate, one or two decimals for shipping days.
- Keep dashboard actions simple: selecting a region, category, or discount bucket should filter the other charts.

## Suggested Dashboard Story

1. Start with overall performance: $2.33M sales, $292.3K profit, and 12.56% margin.
2. Show that Technology and Office Supplies drive most profit while Furniture underperforms.
3. Explain that aggressive discounting is the clearest margin risk.
4. Highlight geographic issues, especially negative-profit states such as Texas, Ohio, Pennsylvania, and Illinois.
5. Close with operations: returns are concentrated in the West, and Standard Class has the longest average shipping time.
