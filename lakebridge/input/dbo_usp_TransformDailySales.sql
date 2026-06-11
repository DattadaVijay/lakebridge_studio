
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
