CREATE TABLE dbo.orders (
    order_id int NOT NULL,
    customer_id int NOT NULL,
    order_date date NOT NULL,
    status nvarchar(20) NOT NULL,
    total_amount decimal NOT NULL,
    created_at datetime2 NOT NULL
);