
CREATE PROCEDURE dbo.usp_GetCustomerOrderSummary
    @region_id INT = NULL, @top_n INT = 10
AS
BEGIN
    SET NOCOUNT ON;
    WITH customer_stats AS (
        SELECT
            c.customer_id,
            c.first_name + ' ' + c.last_name AS full_name,
            r.region_name,
            COUNT(DISTINCT o.order_id) AS order_count,
            ISNULL(SUM(oi.total_price), 0) AS total_spent,
            MAX(o.order_date) AS last_order_date,
            DATEDIFF(day, MAX(o.order_date), GETDATE()) AS days_since_last_order
        FROM dbo.customers c
        INNER JOIN ref.regions r ON c.region_id = r.region_id
        LEFT JOIN dbo.orders o ON c.customer_id = o.customer_id
        LEFT JOIN dbo.order_items oi ON o.order_id = oi.order_id
        WHERE (@region_id IS NULL OR c.region_id = @region_id) AND c.is_active = 1
        GROUP BY c.customer_id, c.first_name, c.last_name, r.region_name
    )
    SELECT TOP (@top_n)
        customer_id, full_name, region_name, order_count, total_spent,
        last_order_date, days_since_last_order,
        RANK() OVER (PARTITION BY region_name ORDER BY total_spent DESC) AS region_rank
    FROM customer_stats ORDER BY total_spent DESC;
END;
