CREATE TABLE dbo.products (
    product_id int NOT NULL,
    product_name nvarchar(100) NOT NULL,
    category nvarchar(50) NOT NULL,
    unit_price decimal NOT NULL,
    stock_qty int NOT NULL,
    is_active bit NOT NULL,
    created_at datetime2 NOT NULL
);