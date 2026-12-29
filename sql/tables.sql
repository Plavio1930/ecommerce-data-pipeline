-- Rebuilt on every run from the silver and bronze files.
DROP VIEW IF EXISTS daily_sales;
DROP VIEW IF EXISTS sales_by_city;
DROP VIEW IF EXISTS sales_by_product;
DROP VIEW IF EXISTS sales_by_status;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;

CREATE TABLE products (
    product_id   TEXT PRIMARY KEY,
    product_name TEXT NOT NULL,
    category     TEXT NOT NULL
);

CREATE TABLE orders (
    order_id    TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    city        TEXT NOT NULL,
    product_id  TEXT NOT NULL,
    quantity    INTEGER NOT NULL,
    unit_price  REAL NOT NULL,
    order_date  TEXT NOT NULL,
    status      TEXT NOT NULL,
    updated_at  TEXT NOT NULL
);
