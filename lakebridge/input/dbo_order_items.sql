CREATE TABLE dbo.order_items (
    item_id int NOT NULL,
    order_id int NOT NULL,
    product_id int NOT NULL,
    quantity int NOT NULL,
    unit_price decimal NOT NULL,
    total_price decimal NOT NULL,
    created_at datetime2 NOT NULL
);