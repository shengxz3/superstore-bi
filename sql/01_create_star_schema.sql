-- Superstore star schema
-- SQLite-compatible SQL.
--
-- Expected staging table:
--   superstore_cleaned
--
-- Load data/processed/superstore_cleaned.csv into a SQLite table named
-- superstore_cleaned before running this script. Example with sqlite3 CLI:
--
--   .mode csv
--   .import --skip 1 data/processed/superstore_cleaned.csv superstore_cleaned

PRAGMA foreign_keys = OFF;

DROP TABLE IF EXISTS fact_orders;
DROP TABLE IF EXISTS dim_returns;
DROP TABLE IF EXISTS dim_shipping;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_location;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_customer;

CREATE TABLE dim_customer (
    customer_key TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    customer_name TEXT NOT NULL,
    segment TEXT NOT NULL
);

INSERT INTO dim_customer (
    customer_key,
    customer_id,
    customer_name,
    segment
)
SELECT DISTINCT
    customer_id AS customer_key,
    customer_id,
    customer_name,
    segment
FROM superstore_cleaned;

CREATE TABLE dim_product (
    product_key TEXT PRIMARY KEY,
    product_id TEXT NOT NULL,
    product_name TEXT NOT NULL,
    category TEXT NOT NULL,
    sub_category TEXT NOT NULL
);

INSERT INTO dim_product (
    product_key,
    product_id,
    product_name,
    category,
    sub_category
)
SELECT
    product_id AS product_key,
    product_id,
    MIN(product_name) AS product_name,
    MIN(category) AS category,
    MIN(sub_category) AS sub_category
FROM superstore_cleaned
GROUP BY product_id;

CREATE TABLE dim_location (
    location_key TEXT PRIMARY KEY,
    country_region TEXT NOT NULL,
    region TEXT NOT NULL,
    regional_manager TEXT,
    state_province TEXT NOT NULL,
    city TEXT NOT NULL,
    postal_code TEXT NOT NULL
);

INSERT INTO dim_location (
    location_key,
    country_region,
    region,
    regional_manager,
    state_province,
    city,
    postal_code
)
SELECT DISTINCT
    country_region || '|' || region || '|' || state_province || '|' || city || '|' || postal_code AS location_key,
    country_region,
    region,
    regional_manager,
    state_province,
    city,
    CAST(postal_code AS TEXT) AS postal_code
FROM superstore_cleaned;

CREATE TABLE dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date TEXT NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    month INTEGER NOT NULL,
    month_name TEXT NOT NULL,
    year_month TEXT NOT NULL,
    day_of_month INTEGER NOT NULL,
    day_of_week INTEGER NOT NULL,
    day_name TEXT NOT NULL
);

INSERT INTO dim_date (
    date_key,
    full_date,
    year,
    quarter,
    month,
    month_name,
    year_month,
    day_of_month,
    day_of_week,
    day_name
)
WITH all_dates AS (
    SELECT DATE(order_date) AS full_date FROM superstore_cleaned
    UNION
    SELECT DATE(ship_date) AS full_date FROM superstore_cleaned
)
SELECT
    CAST(STRFTIME('%Y%m%d', full_date) AS INTEGER) AS date_key,
    full_date,
    CAST(STRFTIME('%Y', full_date) AS INTEGER) AS year,
    ((CAST(STRFTIME('%m', full_date) AS INTEGER) - 1) / 3) + 1 AS quarter,
    CAST(STRFTIME('%m', full_date) AS INTEGER) AS month,
    CASE STRFTIME('%m', full_date)
        WHEN '01' THEN 'January'
        WHEN '02' THEN 'February'
        WHEN '03' THEN 'March'
        WHEN '04' THEN 'April'
        WHEN '05' THEN 'May'
        WHEN '06' THEN 'June'
        WHEN '07' THEN 'July'
        WHEN '08' THEN 'August'
        WHEN '09' THEN 'September'
        WHEN '10' THEN 'October'
        WHEN '11' THEN 'November'
        WHEN '12' THEN 'December'
    END AS month_name,
    STRFTIME('%Y-%m', full_date) AS year_month,
    CAST(STRFTIME('%d', full_date) AS INTEGER) AS day_of_month,
    CAST(STRFTIME('%w', full_date) AS INTEGER) AS day_of_week,
    CASE STRFTIME('%w', full_date)
        WHEN '0' THEN 'Sunday'
        WHEN '1' THEN 'Monday'
        WHEN '2' THEN 'Tuesday'
        WHEN '3' THEN 'Wednesday'
        WHEN '4' THEN 'Thursday'
        WHEN '5' THEN 'Friday'
        WHEN '6' THEN 'Saturday'
    END AS day_name
FROM all_dates;

CREATE TABLE dim_shipping (
    shipping_key TEXT PRIMARY KEY,
    ship_mode TEXT NOT NULL
);

INSERT INTO dim_shipping (
    shipping_key,
    ship_mode
)
SELECT DISTINCT
    LOWER(REPLACE(ship_mode, ' ', '_')) AS shipping_key,
    ship_mode
FROM superstore_cleaned;

CREATE TABLE dim_returns (
    return_key INTEGER PRIMARY KEY,
    returned INTEGER NOT NULL,
    return_status TEXT NOT NULL
);

INSERT INTO dim_returns (
    return_key,
    returned,
    return_status
)
SELECT
    0 AS return_key,
    0 AS returned,
    'Not Returned' AS return_status
UNION ALL
SELECT
    1 AS return_key,
    1 AS returned,
    'Returned' AS return_status;

CREATE TABLE fact_orders (
    order_line_key INTEGER PRIMARY KEY,
    order_id TEXT NOT NULL,
    customer_key TEXT NOT NULL,
    product_key TEXT NOT NULL,
    location_key TEXT NOT NULL,
    order_date_key INTEGER NOT NULL,
    ship_date_key INTEGER NOT NULL,
    shipping_key TEXT NOT NULL,
    return_key INTEGER NOT NULL,
    sales REAL NOT NULL,
    quantity INTEGER NOT NULL,
    discount REAL NOT NULL,
    discount_bucket TEXT NOT NULL,
    profit REAL NOT NULL,
    profit_margin REAL NOT NULL,
    shipping_days INTEGER NOT NULL,
    returned INTEGER NOT NULL,
    FOREIGN KEY (customer_key) REFERENCES dim_customer(customer_key),
    FOREIGN KEY (product_key) REFERENCES dim_product(product_key),
    FOREIGN KEY (location_key) REFERENCES dim_location(location_key),
    FOREIGN KEY (order_date_key) REFERENCES dim_date(date_key),
    FOREIGN KEY (ship_date_key) REFERENCES dim_date(date_key),
    FOREIGN KEY (shipping_key) REFERENCES dim_shipping(shipping_key),
    FOREIGN KEY (return_key) REFERENCES dim_returns(return_key)
);

INSERT INTO fact_orders (
    order_line_key,
    order_id,
    customer_key,
    product_key,
    location_key,
    order_date_key,
    ship_date_key,
    shipping_key,
    return_key,
    sales,
    quantity,
    discount,
    discount_bucket,
    profit,
    profit_margin,
    shipping_days,
    returned
)
SELECT
    CAST(row_id AS INTEGER) AS order_line_key,
    order_id,
    customer_id AS customer_key,
    product_id AS product_key,
    country_region || '|' || region || '|' || state_province || '|' || city || '|' || postal_code AS location_key,
    CAST(STRFTIME('%Y%m%d', DATE(order_date)) AS INTEGER) AS order_date_key,
    CAST(STRFTIME('%Y%m%d', DATE(ship_date)) AS INTEGER) AS ship_date_key,
    LOWER(REPLACE(ship_mode, ' ', '_')) AS shipping_key,
    CAST(returned AS INTEGER) AS return_key,
    CAST(sales AS REAL) AS sales,
    CAST(quantity AS INTEGER) AS quantity,
    CAST(discount AS REAL) AS discount,
    discount_bucket,
    CAST(profit AS REAL) AS profit,
    CAST(profit_margin AS REAL) AS profit_margin,
    CAST(shipping_days AS INTEGER) AS shipping_days,
    CAST(returned AS INTEGER) AS returned
FROM superstore_cleaned;

CREATE INDEX idx_fact_orders_customer_key ON fact_orders(customer_key);
CREATE INDEX idx_fact_orders_product_key ON fact_orders(product_key);
CREATE INDEX idx_fact_orders_location_key ON fact_orders(location_key);
CREATE INDEX idx_fact_orders_order_date_key ON fact_orders(order_date_key);
CREATE INDEX idx_fact_orders_ship_date_key ON fact_orders(ship_date_key);
CREATE INDEX idx_fact_orders_shipping_key ON fact_orders(shipping_key);
CREATE INDEX idx_fact_orders_return_key ON fact_orders(return_key);

PRAGMA foreign_keys = ON;
