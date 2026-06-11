
CREATE VIEW dbo.vw_CustomerLifetimeValue AS
SELECT
    c.customer_id,
    c.first_name + ' ' + c.last_name AS full_name,
    c.email, r.region_name,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(oi.total_price) AS lifetime_value,
    AVG(oi.total_price) AS avg_order_value,
    MIN(o.order_date) AS first_order_date,
    MAX(o.order_date) AS last_order_date,
    DATEDIFF(day, MIN(o.order_date), MAX(o.order_date)) AS customer_tenure_days
FROM dbo.customers c
LEFT JOIN dbo.orders o ON c.customer_id = o.customer_id
LEFT JOIN dbo.order_items oi ON o.order_id = oi.order_id
INNER JOIN ref.regions r ON c.region_id = r.region_id
GROUP BY c.customer_id, c.first_name, c.last_name, c.email, r.region_name;
