-- Each view is saved as lake/gold/<view name>.csv
-- Cancelled orders do not count as sales. sales_by_status shows every order.

CREATE VIEW daily_sales AS
SELECT order_date,
       COUNT(*)                             AS orders,
       SUM(quantity)                        AS units,
       ROUND(SUM(quantity * unit_price), 2) AS revenue
FROM orders
WHERE LOWER(status) NOT IN ('cancelled', 'canceled')
GROUP BY order_date
ORDER BY order_date;

CREATE VIEW sales_by_city AS
SELECT city,
       COUNT(*)                             AS orders,
       COUNT(DISTINCT customer_id)          AS customers,
       ROUND(SUM(quantity * unit_price), 2) AS revenue
FROM orders
WHERE LOWER(status) NOT IN ('cancelled', 'canceled')
GROUP BY city
ORDER BY revenue DESC;

-- LEFT JOIN keeps orders whose product is not in the products list
CREATE VIEW sales_by_product AS
SELECT o.product_id,
       COALESCE(p.product_name, 'Unknown')      AS product_name,
       COALESCE(p.category, 'Unknown')          AS category,
       SUM(o.quantity)                          AS units,
       ROUND(SUM(o.quantity * o.unit_price), 2) AS revenue
FROM orders o
LEFT JOIN products p ON p.product_id = o.product_id
WHERE LOWER(o.status) NOT IN ('cancelled', 'canceled')
GROUP BY o.product_id, p.product_name, p.category
ORDER BY revenue DESC;

CREATE VIEW sales_by_status AS
SELECT status,
       COUNT(*)                             AS orders,
       ROUND(SUM(quantity * unit_price), 2) AS order_value
FROM orders
GROUP BY status
ORDER BY orders DESC;
