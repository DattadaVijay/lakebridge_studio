
CREATE VIEW dbo.vw_SalesByRegion AS
SELECT
    r.region_name, p.category,
    YEAR(o.order_date) AS sale_year, MONTH(o.order_date) AS sale_month,
    SUM(oi.total_price) AS total_revenue,
    COUNT(DISTINCT o.order_id) AS order_count,
    SUM(oi.quantity) AS total_units
FROM dbo.orders o
INNER JOIN dbo.order_items oi ON o.order_id = oi.order_id
INNER JOIN dbo.products p ON oi.product_id = p.product_id
INNER JOIN dbo.customers c ON o.customer_id = c.customer_id
INNER JOIN ref.regions r ON c.region_id = r.region_id
WHERE o.status = 'COMPLETED'
GROUP BY r.region_name, p.category, YEAR(o.order_date), MONTH(o.order_date);
