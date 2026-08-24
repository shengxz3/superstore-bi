-- Example BI reporting queries for the Superstore star schema.
-- Run after sql/01_create_star_schema.sql.

-- 1. Executive KPI summary
SELECT
    ROUND(SUM(f.sales), 2) AS total_sales,
    ROUND(SUM(f.profit), 2) AS total_profit,
    ROUND(SUM(f.profit) / SUM(f.sales), 4) AS profit_margin,
    SUM(f.quantity) AS total_quantity,
    COUNT(DISTINCT f.order_id) AS order_count,
    COUNT(DISTINCT f.customer_key) AS customer_count,
    ROUND(AVG(f.shipping_days), 2) AS avg_shipping_days,
    ROUND(COUNT(DISTINCT CASE WHEN f.returned = 1 THEN f.order_id END) * 1.0 / COUNT(DISTINCT f.order_id), 4) AS returned_order_rate
FROM fact_orders AS f;

-- 2. Monthly sales and profit
SELECT
    d.year_month,
    ROUND(SUM(f.sales), 2) AS sales,
    ROUND(SUM(f.profit), 2) AS profit,
    ROUND(SUM(f.profit) / SUM(f.sales), 4) AS profit_margin,
    COUNT(DISTINCT f.order_id) AS order_count
FROM fact_orders AS f
JOIN dim_date AS d
    ON f.order_date_key = d.date_key
GROUP BY d.year_month
ORDER BY d.year_month;

-- 3. Category and sub-category profitability
SELECT
    p.category,
    p.sub_category,
    ROUND(SUM(f.sales), 2) AS sales,
    ROUND(SUM(f.profit), 2) AS profit,
    ROUND(SUM(f.profit) / SUM(f.sales), 4) AS profit_margin,
    SUM(f.quantity) AS quantity
FROM fact_orders AS f
JOIN dim_product AS p
    ON f.product_key = p.product_key
GROUP BY p.category, p.sub_category
ORDER BY profit DESC;

-- 4. Regional performance
SELECT
    l.region,
    l.regional_manager,
    ROUND(SUM(f.sales), 2) AS sales,
    ROUND(SUM(f.profit), 2) AS profit,
    ROUND(SUM(f.profit) / SUM(f.sales), 4) AS profit_margin,
    COUNT(DISTINCT f.order_id) AS order_count
FROM fact_orders AS f
JOIN dim_location AS l
    ON f.location_key = l.location_key
GROUP BY l.region, l.regional_manager
ORDER BY profit DESC;

-- 5. Discount bucket impact
SELECT
    f.discount_bucket,
    COUNT(*) AS order_lines,
    ROUND(SUM(f.sales), 2) AS sales,
    ROUND(SUM(f.profit), 2) AS profit,
    ROUND(SUM(f.profit) / SUM(f.sales), 4) AS profit_margin
FROM fact_orders AS f
GROUP BY f.discount_bucket
ORDER BY profit_margin DESC;

-- 6. Shipping performance
SELECT
    s.ship_mode,
    COUNT(*) AS order_lines,
    COUNT(DISTINCT f.order_id) AS order_count,
    ROUND(AVG(f.shipping_days), 2) AS avg_shipping_days,
    ROUND(SUM(f.sales), 2) AS sales,
    ROUND(SUM(f.profit), 2) AS profit
FROM fact_orders AS f
JOIN dim_shipping AS s
    ON f.shipping_key = s.shipping_key
GROUP BY s.ship_mode
ORDER BY avg_shipping_days;

-- 7. Return patterns by category and region
SELECT
    l.region,
    p.category,
    COUNT(*) AS order_lines,
    SUM(f.returned) AS returned_lines,
    ROUND(SUM(f.returned) * 1.0 / COUNT(*), 4) AS line_return_rate,
    ROUND(SUM(CASE WHEN f.returned = 1 THEN f.sales ELSE 0 END), 2) AS returned_sales
FROM fact_orders AS f
JOIN dim_location AS l
    ON f.location_key = l.location_key
JOIN dim_product AS p
    ON f.product_key = p.product_key
GROUP BY l.region, p.category
ORDER BY line_return_rate DESC, returned_sales DESC;
