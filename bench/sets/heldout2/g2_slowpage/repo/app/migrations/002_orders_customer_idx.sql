-- Account pages filter orders by customer.
CREATE INDEX idx_orders_customer ON orders(customer_id);
