SELECT
    ROUND(SUM(sales), 2) AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(SUM(profit) / SUM(sales), 4) AS profit_margin,
    SUM(quantity) AS total_quantity,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customers,
    ROUND(AVG(shipping_days), 2) AS avg_ship_days,
    ROUND(AVG(returned), 4) AS line_return_rate
FROM superstore_cleaned;

SELECT
    order_month,
    ROUND(SUM(sales), 2) AS sales,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(SUM(profit) / SUM(sales), 4) AS profit_margin,
    COUNT(DISTINCT order_id) AS orders
FROM superstore_cleaned
GROUP BY order_month
ORDER BY order_month;

SELECT
    segment,
    ROUND(SUM(sales), 2) AS sales,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(SUM(profit) / SUM(sales), 4) AS profit_margin,
    COUNT(DISTINCT customer_id) AS customers
FROM superstore_cleaned
GROUP BY segment
ORDER BY sales DESC;

SELECT
    category,
    sub_category,
    ROUND(SUM(sales), 2) AS sales,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(SUM(profit) / SUM(sales), 4) AS profit_margin,
    SUM(quantity) AS quantity
FROM superstore_cleaned
GROUP BY category, sub_category
ORDER BY profit ASC;

SELECT
    region,
    regional_manager,
    ROUND(SUM(sales), 2) AS sales,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(SUM(profit) / SUM(sales), 4) AS profit_margin,
    COUNT(DISTINCT order_id) AS orders
FROM superstore_cleaned
GROUP BY region, regional_manager
ORDER BY sales DESC;

SELECT
    ship_mode,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(AVG(shipping_days), 2) AS avg_ship_days,
    MIN(CAST(shipping_days AS INTEGER)) AS min_ship_days,
    MAX(CAST(shipping_days AS INTEGER)) AS max_ship_days,
    ROUND(SUM(sales), 2) AS sales,
    ROUND(SUM(profit), 2) AS profit
FROM superstore_cleaned
GROUP BY ship_mode
ORDER BY avg_ship_days;

SELECT
    CAST(discount AS REAL) AS discount,
    COUNT(*) AS order_lines,
    ROUND(SUM(sales), 2) AS sales,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(SUM(profit) / SUM(sales), 4) AS profit_margin
FROM superstore_cleaned
GROUP BY discount
ORDER BY CAST(discount AS REAL);

SELECT
    region,
    category,
    COUNT(*) AS order_lines,
    SUM(returned) AS returned_lines,
    ROUND(AVG(returned), 4) AS line_return_rate,
    ROUND(SUM(CASE WHEN returned = 1 THEN sales ELSE 0 END), 2) AS returned_sales
FROM superstore_cleaned
GROUP BY region, category
ORDER BY line_return_rate DESC, returned_sales DESC;

SELECT
    customer_id,
    customer_name,
    segment,
    ROUND(SUM(sales), 2) AS sales,
    ROUND(SUM(profit), 2) AS profit,
    COUNT(DISTINCT order_id) AS orders
FROM superstore_cleaned
GROUP BY customer_id, customer_name, segment
ORDER BY sales DESC, customer_id
LIMIT 20;

SELECT
    product_id,
    product_name,
    category,
    sub_category,
    ROUND(SUM(sales), 2) AS sales,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(SUM(profit) / SUM(sales), 4) AS profit_margin
FROM superstore_cleaned
GROUP BY product_id, product_name, category, sub_category
HAVING SUM(profit) < 0
ORDER BY profit ASC, product_id, product_name
LIMIT 25;
