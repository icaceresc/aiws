# Synthetic evidence

- E1, source DDL v1: `source.orders(order_id INTEGER PRIMARY KEY, customer_id INTEGER, amount DECIMAL)`; `source.customer(customer_id INTEGER PRIMARY KEY)`; orders.customer_id references customer.customer_id. DDL does not declare customer_id NOT NULL.
- E2, pipeline spec v1: architecture documentation explicitly identifies `bronze.orders_raw` as a persisted Bronze object; it is ingested from `source.orders`, preserving all three columns and rows on daily scheduled loads. No history or overwrite strategy stated.
- E3, transformation SQL and architecture documentation v1: explicitly identify `silver.customer_totals` as a persisted Silver object; it groups `bronze.orders_raw` by customer_id and sums amount as total_amount. No refresh schedule is provided.
- E4, editorial note v1: a human curated that amount is the order amount; no currency specified.
- No other objects, layers, owner, time semantics, or cardinality information are supplied.
