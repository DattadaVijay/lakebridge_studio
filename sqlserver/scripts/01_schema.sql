USE RetailDB;
GO

CREATE TABLE ref.regions (
    region_id   INT IDENTITY(1,1) PRIMARY KEY,
    region_name NVARCHAR(50)  NOT NULL,
    country     NVARCHAR(50)  NOT NULL DEFAULT 'Canada',
    created_at  DATETIME2     NOT NULL DEFAULT GETDATE()
);
GO

CREATE TABLE dbo.customers (
    customer_id INT IDENTITY(1,1) PRIMARY KEY,
    first_name  NVARCHAR(50)  NOT NULL,
    last_name   NVARCHAR(50)  NOT NULL,
    email       NVARCHAR(100) NOT NULL UNIQUE,
    region_id   INT           NOT NULL REFERENCES ref.regions(region_id),
    signup_date DATE          NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    is_active   BIT           NOT NULL DEFAULT 1,
    created_at  DATETIME2     NOT NULL DEFAULT GETDATE()
);
GO

CREATE TABLE dbo.products (
    product_id   INT IDENTITY(1,1) PRIMARY KEY,
    product_name NVARCHAR(100) NOT NULL,
    category     NVARCHAR(50)  NOT NULL,
    unit_price   DECIMAL(10,2) NOT NULL,
    stock_qty    INT           NOT NULL DEFAULT 0,
    is_active    BIT           NOT NULL DEFAULT 1,
    created_at   DATETIME2     NOT NULL DEFAULT GETDATE()
);
GO

CREATE TABLE dbo.orders (
    order_id     INT IDENTITY(1,1) PRIMARY KEY,
    customer_id  INT           NOT NULL REFERENCES dbo.customers(customer_id),
    order_date   DATE          NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    status       NVARCHAR(20)  NOT NULL DEFAULT 'PENDING',
    total_amount DECIMAL(10,2) NOT NULL DEFAULT 0,
    created_at   DATETIME2     NOT NULL DEFAULT GETDATE()
);
GO

CREATE TABLE dbo.order_items (
    item_id     INT IDENTITY(1,1) PRIMARY KEY,
    order_id    INT           NOT NULL REFERENCES dbo.orders(order_id),
    product_id  INT           NOT NULL REFERENCES dbo.products(product_id),
    quantity    INT           NOT NULL,
    unit_price  DECIMAL(10,2) NOT NULL,
    total_price DECIMAL(10,2) NOT NULL,
    created_at  DATETIME2     NOT NULL DEFAULT GETDATE()
);
GO

CREATE TABLE dbo.sales_daily (
    sale_date      DATE          NOT NULL,
    region_id      INT           NOT NULL,
    product_id     INT           NOT NULL,
    total_quantity INT           NOT NULL DEFAULT 0,
    total_revenue  DECIMAL(12,2) NOT NULL DEFAULT 0,
    order_count    INT           NOT NULL DEFAULT 0,
    updated_at     DATETIME2     NOT NULL DEFAULT GETDATE(),
    CONSTRAINT PK_sales_daily PRIMARY KEY (sale_date, region_id, product_id)
);
GO
