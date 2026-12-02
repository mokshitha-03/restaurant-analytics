USE restaurant_analytics;

SELECT * FROM customers;

SELECT * FROM categories;

SELECT * FROM menu_items;

SELECT * FROM orders;

SELECT * FROM order_items;

SELECT * FROM payments;

SELECT * FROM menu_performance
ORDER BY units_sold DESC;

SELECT * FROM daily_sales;

-- Final project summary

SELECT
    (SELECT COUNT(*) FROM customers) AS customers,
    (SELECT COUNT(*) FROM categories) AS categories,
    (SELECT COUNT(*) FROM menu_items) AS menu_items,
    (SELECT COUNT(*) FROM orders) AS orders,
    (SELECT COUNT(*) FROM order_items) AS order_items,
    (SELECT COUNT(*) FROM payments) AS payments,
    (SELECT SUM(revenue) FROM menu_performance)
        AS total_revenue;