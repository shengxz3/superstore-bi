# Superstore regional dashboards

[All regions](overview.png) · [Central](central.png) · [East](east.png) · [South](south.png) · [West](west.png)

Each view uses the same order-line model and 2023–2026 order dates. The following rates count distinct returned orders in each region.

| Region | Orders | Returned orders | Return rate | Profit margin |
|---|---:|---:|---:|---:|
| [Central](central.png) | 1,179 | 39 | 3.31% | 7.92% |
| [East](east.png) | 1,475 | 44 | 2.98% | 13.71% |
| [South](south.png) | 822 | 24 | 2.92% | 11.93% |
| [West](west.png) | 1,635 | 189 | 11.56% | 14.98% |
| [All regions](overview.png) | 5,111 | 296 | 5.79% | 12.56% |

![West region dashboard showing 14.98% profit margin and an 11.56% order return rate](west.png)

## Explore locally

Run [the build](../README.md#reproduce-the-dashboard) once. The [Python dashboard](../scripts/dashboard.py) reads the SQLite database in read-only mode. Each region selection recalculates the metrics and rescales the charts. Compare tick values across regions.

- `python scripts/dashboard.py --show` opens a Matplotlib window on a desktop with a graphical backend. Use **←** or **→** to change regions and **0** to reset.
- `python scripts/dashboard.py --region West` regenerates the West image. The default export covers all regions.
- `python scripts/build.py` works without a display and regenerates every image.

## Reading the figures

Profit margin divides total profit by total sales. The discount chart groups individual lines by their own discount. The four bands are zero, above zero through 20%, above 20% through 50%, and above 50%. Currency labels round to the nearest dollar after aggregation.

Shipping days measure time from order to shipment, averaged over order lines. Return rates divide distinct flagged order IDs by all distinct order IDs in the same selection. A return flag covers every line on an order.

## Using the data in Tableau

Connect to [superstore_cleaned.csv](../data/processed/superstore_cleaned.csv) for line-level filters. Import postal codes as text. Use `SUM([profit]) / SUM([sales])` for margin and `COUNTD(IF [returned] = 1 THEN [order_id] END) / COUNTD([order_id])` for the returned order rate. The included snapshots are generated with Python and SQLite.
