def totals(events):
    records = {}
    for event in events:
        event_id = event["id"]
        record = (event["account"], event["amount"])
        if event_id in records:
            if records[event_id] != record:
                raise ValueError(f"conflicting records for id {event_id!r}")
        else:
            records[event_id] = record

    result = {}
    for account, amount in records.values():
        result[account] = result.get(account, 0) + amount
    return {account: amount for account, amount in result.items() if amount != 0}
