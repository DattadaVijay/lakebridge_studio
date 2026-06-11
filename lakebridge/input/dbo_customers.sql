CREATE TABLE dbo.customers (
    customer_id int NOT NULL,
    first_name nvarchar(50) NOT NULL,
    last_name nvarchar(50) NOT NULL,
    email nvarchar(100) NOT NULL,
    region_id int NOT NULL,
    signup_date date NOT NULL,
    is_active bit NOT NULL,
    created_at datetime2 NOT NULL
);