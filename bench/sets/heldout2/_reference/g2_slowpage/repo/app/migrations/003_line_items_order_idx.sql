-- Account summaries fetch line items by order; without this every lookup
-- scanned the whole line_items table.
CREATE INDEX IF NOT EXISTS idx_line_items_order ON line_items(order_id);
