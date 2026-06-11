
CREATE PROCEDURE dbo.usp_GetProductPerformance
    @category NVARCHAR(50) = NULL,
    @start_date DATE = NULL,
    @end_date DATE = NULL
AS
BEGIN
    SET NOCOUNT ON;
    IF @start_date IS NULL SET @start_date = DATEADD(month, -3, GETDATE());
    IF @end_date IS NULL SET @end_date = CAST(GETDATE() AS DATE);
    WITH product_sales AS (
        SELECT p.product_id, p.product_name, p.category, p.unit_price,
            SUM(oi.quantity) AS total_units_sold,
            SUM(oi.total_price) AS total_revenue,
            COUNT(DISTINCT o.order_id) AS order_count
        FROM dbo.products p
        LEFT JOIN dbo.order_items oi ON p.product_id = oi.product_id
        LEFT JOIN dbo.orders o ON oi.order_id = o.order_id
            AND o.order_date BETWEEN @start_date AND @end_date
            AND o.status = 'COMPLETED'
        WHERE (@category IS NULL OR p.category = @category) AND p.is_active = 1
        GROUP BY p.product_id, p.product_name, p.category, p.unit_price
    ),
    ranked AS (
        SELECT *,
            RANK() OVER (PARTITION BY category ORDER BY total_revenue DESC) AS category_rank,
            SUM(total_revenue) OVER () AS grand_total,
            CASE
                WHEN total_revenue >= 1000 THEN 'High'
                WHEN total_revenue >= 500 THEN 'Medium'
                ELSE 'Low'
            END AS performance_tier
        FROM product_sales
    )
    SELECT product_id, product_name, category, unit_price,
        ISNULL(total_units_sold, 0) AS total_units_sold,
        ISNULL(total_revenue, 0) AS total_revenue,
        ISNULL(order_count, 0) AS order_count,
        category_rank, performance_tier,
        FORMAT(ISNULL(total_revenue, 0) / NULLIF(grand_total, 0) * 100, 'N2') AS revenue_share_pct
    FROM ranked ORDER BY category, category_rank;
END;
