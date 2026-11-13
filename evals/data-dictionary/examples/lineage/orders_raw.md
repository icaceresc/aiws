# bronze.orders_raw

Fields: order_id, customer_id, amount copied from [orders](orders.md), E2; physical types and constraints not supplied. Grain: input rows preserved per load (E2); uniqueness across loads unknown. Time/update: daily scheduled ingestion; retention and overwrite unknown (E2). Owner: unknown. Curation: pending. Relationships: unknown; copied customer_id does not by itself prove a join. Lineage: receives source.orders through ingestion and feeds [customer_totals](customer_totals.md) (E2, E3). Evidence: [E2-E3](evidence.md).
