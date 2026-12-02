-- RESTAURANT ORDERS AND MENU PERFORMANCE ANALYTICS

-- 1. CREATE DATABASE

CREATE DATABASE IF NOT EXISTS restaurant_analytics;

USE restaurant_analytics;


-- 2. CREATE CUSTOMERS TABLE

CREATE TABLE IF NOT EXISTS customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    phone VARCHAR(15) UNIQUE,
    email VARCHAR(100)
);


-- 3. CREATE CATEGORIES TABLE

CREATE TABLE IF NOT EXISTS categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(50) NOT NULL UNIQUE
);


-- 4. CREATE MENU ITEMS TABLE

CREATE TABLE IF NOT EXISTS menu_items (
    item_id INT AUTO_INCREMENT PRIMARY KEY,
    category_id INT NOT NULL,
    item_name VARCHAR(100) NOT NULL,
    price DECIMAL(10,2) NOT NULL CHECK (price > 0),
    FOREIGN KEY (category_id)
        REFERENCES categories(category_id)
);


-- 5. CREATE ORDERS TABLE

CREATE TABLE IF NOT EXISTS orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    order_date DATETIME NOT NULL
        DEFAULT CURRENT_TIMESTAMP,
    status ENUM('Pending','Completed','Cancelled')
        NOT NULL DEFAULT 'Pending',
    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id)
);


-- 6. CREATE ORDER ITEMS TABLE

CREATE TABLE IF NOT EXISTS order_items (
    order_item_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    item_id INT NOT NULL,
    quantity INT NOT NULL CHECK (quantity > 0),
    unit_price DECIMAL(10,2) NOT NULL
        CHECK (unit_price > 0),
    FOREIGN KEY (order_id)
        REFERENCES orders(order_id),
    FOREIGN KEY (item_id)
        REFERENCES menu_items(item_id),
    UNIQUE (order_id, item_id)
);


-- 7. CREATE PAYMENTS TABLE

CREATE TABLE IF NOT EXISTS payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    amount DECIMAL(10,2) NOT NULL CHECK (amount > 0),
    method ENUM('Cash','Card','UPI') NOT NULL,
    status ENUM('Pending','Paid','Failed')
        NOT NULL DEFAULT 'Pending',
    FOREIGN KEY (order_id)
        REFERENCES orders(order_id)
);


-- 8. INSERT CUSTOMER DATA

INSERT INTO customers
(customer_id, customer_name, phone, email)
VALUES
(1,'Rahul Sharma','9000000001','rahul@example.com'),
(2,'Priya Reddy','9000000002','priya@example.com'),
(3,'Arjun Kumar','9000000003','arjun@example.com'),
(4,'Sneha Rao','9000000004','sneha@example.com'),
(5,'Ananya Singh','9000000005','ananya@example.com'),
(6,'Kiran Patel','9000000006','kiran@example.com');


-- 9. INSERT FOOD CATEGORIES

INSERT INTO categories
(category_id, category_name)
VALUES
(1,'Starters'),
(2,'Main Course'),
(3,'Beverages'),
(4,'Desserts');


-- 10. INSERT MENU ITEMS

INSERT INTO menu_items
(item_id, category_id, item_name, price)
VALUES
(1,1,'Paneer Tikka',180),
(2,1,'Chicken 65',220),
(3,2,'Chicken Biryani',250),
(4,2,'Veg Biryani',180),
(5,2,'Paneer Butter Masala',240),
(6,2,'Butter Naan',40),
(7,3,'Fresh Lime Soda',80),
(8,3,'Cold Coffee',120),
(9,4,'Gulab Jamun',70),
(10,4,'Chocolate Brownie',150);


-- 11. INSERT ORDER DATA

INSERT INTO orders
(order_id, customer_id, order_date, status)
VALUES
(1,1,'2026-11-25 12:30:00','Completed'),
(2,2,'2026-11-25 13:15:00','Completed'),
(3,3,'2026-11-26 19:00:00','Completed'),
(4,1,'2026-11-26 20:00:00','Completed'),
(5,4,'2026-11-27 12:45:00','Completed'),
(6,5,'2026-11-27 19:30:00','Completed'),
(7,2,'2026-11-28 13:00:00','Completed'),
(8,6,'2026-11-28 20:15:00','Completed'),
(9,3,'2026-11-29 12:00:00','Pending'),
(10,4,'2026-11-29 14:00:00','Cancelled');


-- 12. INSERT ORDER ITEM DETAILS

INSERT INTO order_items
(order_id, item_id, quantity, unit_price)
VALUES
(1,3,2,250),
(1,7,2,80),
(2,5,1,240),
(2,6,3,40),
(2,9,2,70),
(3,2,1,220),
(3,3,1,250),
(3,8,1,120),
(4,3,2,250),
(4,9,1,70),
(5,1,2,180),
(5,4,2,180),
(6,5,2,240),
(6,6,4,40),
(6,7,2,80),
(7,3,1,250),
(7,8,2,120),
(8,2,2,220),
(8,3,2,250),
(8,9,2,70),
(9,4,1,180),
(10,1,1,180);


-- 13. GENERATE PAYMENT RECORDS

INSERT INTO payments
(order_id, amount, method, status)
SELECT
    o.order_id,
    SUM(oi.quantity * oi.unit_price),
    CASE MOD(o.order_id,3)
        WHEN 0 THEN 'Cash'
        WHEN 1 THEN 'UPI'
        ELSE 'Card'
    END,
    'Paid'
FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
WHERE o.status = 'Completed'
GROUP BY o.order_id;


-- 14. DISPLAY ALL TABLES AND RECORDS

SHOW TABLES;

SELECT * FROM customers;

SELECT * FROM categories;

SELECT * FROM menu_items;

SELECT * FROM orders;

SELECT * FROM order_items;

SELECT * FROM payments;


-- 15. CREATE MENU PERFORMANCE VIEW

CREATE OR REPLACE VIEW menu_performance AS
SELECT
    m.item_id,
    m.item_name,
    c.category_name,
    SUM(
        CASE WHEN o.status = 'Completed'
        THEN oi.quantity
        ELSE 0 END
    ) AS units_sold,
    SUM(
        CASE WHEN o.status = 'Completed'
        THEN oi.quantity * oi.unit_price
        ELSE 0 END
    ) AS revenue
FROM menu_items m
JOIN categories c
    ON m.category_id = c.category_id
LEFT JOIN order_items oi
    ON m.item_id = oi.item_id
LEFT JOIN orders o
    ON oi.order_id = o.order_id
GROUP BY
    m.item_id,
    m.item_name,
    c.category_name;


-- 16. CREATE DAILY SALES VIEW

CREATE OR REPLACE VIEW daily_sales AS
SELECT
    DATE(o.order_date) AS sales_date,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(oi.quantity * oi.unit_price) AS total_revenue
FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
WHERE o.status = 'Completed'
GROUP BY DATE(o.order_date);


-- 17. DISPLAY COMPLETE ORDER HISTORY

SELECT
    o.order_id,
    c.customer_name,
    m.item_name,
    oi.quantity,
    oi.unit_price,
    oi.quantity * oi.unit_price AS line_total,
    o.status
FROM orders o
JOIN customers c
    ON o.customer_id = c.customer_id
JOIN order_items oi
    ON o.order_id = oi.order_id
JOIN menu_items m
    ON oi.item_id = m.item_id
ORDER BY o.order_id, oi.order_item_id;


-- 18. TOTAL ORDERS BY STATUS

SELECT
    status,
    COUNT(*) AS total_orders
FROM orders
GROUP BY status;


-- 19. TOTAL RESTAURANT REVENUE

SELECT
    COALESCE(SUM(revenue),0) AS total_revenue
FROM menu_performance;


-- 20. BEST SELLING MENU ITEMS

SELECT *
FROM menu_performance
ORDER BY units_sold DESC, item_id;


-- 21. HIGHEST REVENUE MENU ITEMS

SELECT *
FROM menu_performance
ORDER BY revenue DESC, item_id;


-- 22. MENU ITEMS THAT HAVE NEVER BEEN SOLD

SELECT item_name
FROM menu_performance
WHERE units_sold = 0;


-- 23. REVENUE BY FOOD CATEGORY

SELECT
    category_name,
    SUM(revenue) AS category_revenue
FROM menu_performance
GROUP BY category_name
ORDER BY category_revenue DESC;


-- 24. DAILY SALES ANALYSIS

SELECT *
FROM daily_sales
ORDER BY sales_date;


-- 25. HIGHEST REVENUE DAY

SELECT *
FROM daily_sales
ORDER BY total_revenue DESC
LIMIT 1;


-- 26. ITEMS PRICED ABOVE AVERAGE
-- Example of a subquery

SELECT item_name, price
FROM menu_items
WHERE price > (
    SELECT AVG(price)
    FROM menu_items
);


-- 27. REPEAT CUSTOMER ANALYSIS

SELECT
    c.customer_id,
    c.customer_name,
    COUNT(o.order_id) AS completed_orders
FROM customers c
JOIN orders o
    ON c.customer_id = o.customer_id
WHERE o.status = 'Completed'
GROUP BY c.customer_id, c.customer_name
HAVING COUNT(o.order_id) > 1;


-- 28. PAYMENT METHOD ANALYSIS

SELECT
    method,
    COUNT(*) AS payment_count,
    SUM(amount) AS total_paid
FROM payments
WHERE status = 'Paid'
GROUP BY method
ORDER BY total_paid DESC;


-- 29. AVERAGE ORDER VALUE

SELECT
    SUM(total_revenue) /
    NULLIF(SUM(total_orders),0)
    AS average_order_value
FROM daily_sales;


-- 30. FINAL PROJECT VERIFICATION

SELECT
    (SELECT COUNT(*) FROM customers) AS customers,
    (SELECT COUNT(*) FROM categories) AS categories,
    (SELECT COUNT(*) FROM menu_items) AS menu_items,
    (SELECT COUNT(*) FROM orders) AS orders,
    (SELECT COUNT(*) FROM order_items) AS order_items,
    (SELECT COUNT(*) FROM payments) AS payments,
    (SELECT SUM(revenue) FROM menu_performance)
        AS total_revenue;