-- 1. Customer segment summary
SELECT
    customer_segment,
    COUNT(*) AS customer_count,
    ROUND(SUM(total_spent), 2) AS total_revenue,
    ROUND(AVG(total_spent), 2) AS average_customer_value,
    SUM(total_orders) AS total_orders
FROM customer_360
GROUP BY customer_segment
ORDER BY total_revenue DESC;


-- 2. Top 10 customers by spending
SELECT
    customer_id,
    customer_full_name,
    state,
    total_orders,
    total_spent,
    average_order_value,
    customer_segment
FROM customer_360
ORDER BY total_spent DESC
LIMIT 10;


-- 3. Customers with open support issues
SELECT
    customer_id,
    customer_full_name,
    total_spent,
    open_support_tickets,
    high_priority_tickets,
    customer_segment
FROM customer_360
WHERE open_support_tickets > 0
ORDER BY high_priority_tickets DESC, total_spent DESC;


-- 4. Revenue by state
SELECT
    state,
    COUNT(*) AS customer_count,
    ROUND(SUM(total_spent), 2) AS total_revenue,
    ROUND(AVG(total_spent), 2) AS average_customer_value
FROM customer_360
GROUP BY state
ORDER BY total_revenue DESC;


-- 5. High-value customers needing support attention
SELECT
    customer_id,
    customer_full_name,
    total_spent,
    total_orders,
    open_support_tickets,
    high_priority_tickets
FROM customer_360
WHERE customer_segment IN ('VIP', 'High Value')
  AND open_support_tickets > 0
ORDER BY high_priority_tickets DESC, total_spent DESC;