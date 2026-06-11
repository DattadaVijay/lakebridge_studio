USE RetailDB;
GO

INSERT INTO ref.regions (region_name, country) VALUES
('West', 'Canada'), ('East', 'Canada'), ('Central', 'Canada'),
('Prairie', 'Canada'), ('Atlantic', 'Canada');
GO

INSERT INTO dbo.customers (first_name, last_name, email, region_id, signup_date) VALUES
('Vijay',  'Dattada', 'vijay@example.com',  1, '2023-01-15'),
('Suma',   'Dattada', 'suma@example.com',   1, '2023-02-01'),
('Jenit',  'Jain',    'jenit@example.com',  2, '2023-03-10'),
('Alice',  'Martin',  'alice@example.com',  3, '2023-04-05'),
('Bob',    'Singh',   'bob@example.com',    4, '2023-05-20'),
('Carol',  'Chen',    'carol@example.com',  5, '2023-06-15'),
('David',  'Kumar',   'david@example.com',  2, '2023-07-01'),
('Emma',   'Patel',   'emma@example.com',   1, '2023-08-12'),
('Frank',  'Wilson',  'frank@example.com',  3, '2023-09-01'),
('Grace',  'Lee',     'grace@example.com',  4, '2023-10-15');
GO

INSERT INTO dbo.products (product_name, category, unit_price, stock_qty) VALUES
('Laptop Pro 15', 'Electronics', 1299.99, 50),
('Wireless Mouse', 'Electronics', 29.99, 200),
('Standing Desk', 'Furniture', 499.99, 30),
('Office Chair', 'Furniture', 299.99, 45),
('USB-C Hub', 'Electronics', 49.99, 150),
('Mechanical Keyboard', 'Electronics', 89.99, 100),
('Monitor 27"', 'Electronics', 399.99, 60),
('Desk Lamp', 'Furniture', 39.99, 120),
('Webcam HD', 'Electronics', 79.99, 80),
('Notebook Set', 'Stationery', 19.99, 300);
GO

INSERT INTO dbo.orders (customer_id, order_date, status, total_amount) VALUES
(1, '2024-01-10', 'COMPLETED', 1329.98), (2, '2024-01-15', 'COMPLETED', 299.99),
(3, '2024-02-01', 'COMPLETED', 449.97),  (4, '2024-02-14', 'COMPLETED', 799.98),
(5, '2024-03-05', 'COMPLETED', 1299.99), (6, '2024-03-20', 'COMPLETED', 169.97),
(7, '2024-04-01', 'COMPLETED', 499.99),  (8, '2024-04-15', 'COMPLETED', 429.98),
(9, '2024-05-01', 'COMPLETED', 349.98),  (10,'2024-05-15', 'COMPLETED', 119.98);
GO

INSERT INTO dbo.order_items (order_id, product_id, quantity, unit_price, total_price) VALUES
(1,1,1,1299.99,1299.99),(1,2,1,29.99,29.99),(2,4,1,299.99,299.99),
(3,2,3,29.99,89.97),(3,5,3,49.99,149.97),(3,10,3,19.99,59.97),
(4,6,2,89.99,179.98),(4,9,2,79.99,159.98),(4,8,2,39.99,79.98),
(5,1,1,1299.99,1299.99),(6,8,1,39.99,39.99),(6,10,5,19.99,99.95),
(6,2,1,29.99,29.99),(7,3,1,499.99,499.99),(8,7,1,399.99,399.99),
(8,2,1,29.99,29.99),(9,6,1,89.99,89.99),(9,5,2,49.99,99.98),
(9,10,5,19.99,99.95),(10,2,1,29.99,29.99),(10,8,1,39.99,39.99),(10,10,2,19.99,39.98);
GO
