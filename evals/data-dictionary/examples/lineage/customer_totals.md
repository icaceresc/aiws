# silver.customer_totals

Fields: customer_id and total_amount (sum of amount), E3; physical types unknown. Grain: one result group per customer_id in each execution, including a possible null group; persistence across executions unknown. Time/update: schedule and retention unknown. Owner: unknown. Curation: pending. Relationships: unknown; grouping by customer_id does not prove a foreign key. Lineage: [orders_raw](orders_raw.md) grouped by customer_id with sum(amount), changing grain from input rows to customer groups (E3). Evidence: [E3](evidence.md).
