-- Superstore BI Dashboard analysis queries
-- These queries are SQLite-compatible and assume scripts/build_processed_data.py
-- has created data/processed/superstore.db with an orders table.

-- 1. Executive KPI summary
SELECT
    ROUND(SUM(sales), 2) AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(SUM(profit) / SUM(sales), 4) AS profit_margin,
    SUM(quantity) AS total_quantity,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customers,
    ROUND(AVG(ship_days), 2) AS avg_ship_days,
    ROUND(AVG(is_returned), 4) AS line_return_rate
FROM orders;

-- 2. Sales and profit by month
SELECT
    order_month,
    ROUND(SUM(sales), 2) AS sales,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(SUM(profit) / SUM(sales), 4) AS profit_margin,
    COUNT(DISTINCT order_id) AS orders
FROM orders
GROUP BY order_month
ORDER BY order_month;

-- 3. Segment performance
SELECT
    segment,
    ROUND(SUM(sales), 2) AS sales,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(SUM(profit) / SUM(sales), 4) AS profit_margin,
    COUNT(DISTINCT customer_id) AS customers
FROM orders
GROUP BY segment
ORDER BY sales DESC;

-- 4. Category and sub-category profitability
SELECT
    category,
    sub_category,
    ROUND(SUM(sales), 2) AS sales,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(SUM(profit) / SUM(sales), 4) AS profit_margin,
    SUM(quantity) AS quantity
FROM orders
GROUP BY category, sub_category
ORDER BY profit ASC;

-- 5. Regional performance by manager
SELECT
    region,
    regional_manager,
    ROUND(SUM(sales), 2) AS sales,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(SUM(profit) / SUM(sales), 4) AS profit_margin,
    COUNT(DISTINCT order_id) AS orders
FROM orders
GROUP BY region, regional_manager
ORDER BY sales DESC;

-- 6. Shipping efficiency by ship mode
SELECT
    ship_mode,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(AVG(ship_days), 2) AS avg_ship_days,
    MIN(ship_days) AS min_ship_days,
    MAX(ship_days) AS max_ship_days,
    ROUND(SUM(sales), 2) AS sales,
    ROUND(SUM(profit), 2) AS profit
FROM orders
GROUP BY ship_mode
ORDER BY avg_ship_days;

-- 7. Discount impact on margin
SELECT
    discount,
    COUNT(*) AS order_lines,
    ROUND(SUM(sales), 2) AS sales,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(SUM(profit) / SUM(sales), 4) AS profit_margin
FROM orders
GROUP BY discount
ORDER BY discount;

-- 8. Return patterns by category and region
SELECT
    region,
    category,
    COUNT(*) AS order_lines,
    SUM(is_returned) AS returned_lines,
    ROUND(AVG(is_returned), 4) AS line_return_rate,
    ROUND(SUM(CASE WHEN is_returned = 1 THEN sales ELSE 0 END), 2) AS returned_sales
FROM orders
GROUP BY region, category
ORDER BY line_return_rate DESC, returned_sales DESC;

-- 9. Top customers by sales
SELECT
    customer_id,
    customer_name,
    segment,
    ROUND(SUM(sales), 2) AS sales,
    ROUND(SUM(profit), 2) AS profit,
    COUNT(DISTINCT order_id) AS orders
FROM orders
GROUP BY customer_id, customer_name, segment
ORDER BY sales DESC
LIMIT 20;

-- 10. Loss-making products
SELECT
    product_id,
    product_name,
    category,
    sub_category,
    ROUND(SUM(sales), 2) AS sales,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(SUM(profit) / SUM(sales), 4) AS profit_margin
FROM orders
GROUP BY product_id, product_name, category, sub_category
HAVING SUM(profit) < 0
ORDER BY profit ASC
LIMIT 25;
