CREATE TABLE dbo.sales_daily (
    sale_date date NOT NULL,
    region_id int NOT NULL,
    product_id int NOT NULL,
    total_quantity int NOT NULL,
    total_revenue decimal NOT NULL,
    order_count int NOT NULL,
    updated_at datetime2 NOT NULL
);