USE RetailDB;
GO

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
GO

CREATE PROCEDURE dbo.usp_TransformDailySales
    @sale_date DATE = NULL
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRY
        IF @sale_date IS NULL
            SET @sale_date = CAST(DATEADD(day, -1, GETDATE()) AS DATE);
        DELETE FROM dbo.sales_daily WHERE sale_date = @sale_date;
        MERGE INTO dbo.sales_daily AS target
        USING (
            SELECT o.order_date AS sale_date, c.region_id, oi.product_id,
                SUM(oi.quantity) AS total_quantity,
                SUM(oi.total_price) AS total_revenue,
                COUNT(DISTINCT o.order_id) AS order_count
            FROM dbo.orders o
            INNER JOIN dbo.order_items oi ON o.order_id = oi.order_id
            INNER JOIN dbo.customers c ON o.customer_id = c.customer_id
            WHERE o.order_date = @sale_date AND o.status = 'COMPLETED'
            GROUP BY o.order_date, c.region_id, oi.product_id
        ) AS source
        ON target.sale_date = source.sale_date
        AND target.region_id = source.region_id
        AND target.product_id = source.product_id
        WHEN MATCHED THEN UPDATE SET
            total_quantity = source.total_quantity,
            total_revenue = source.total_revenue,
            order_count = source.order_count,
            updated_at = GETDATE()
        WHEN NOT MATCHED THEN INSERT
            (sale_date, region_id, product_id, total_quantity, total_revenue, order_count)
        VALUES
            (source.sale_date, source.region_id, source.product_id,
             source.total_quantity, source.total_revenue, source.order_count);
    END TRY
    BEGIN CATCH
        DECLARE @err NVARCHAR(500) = ERROR_MESSAGE();
        RAISERROR(@err, 16, 1);
    END CATCH
END;
GO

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
GO
