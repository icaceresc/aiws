def totals(events):
    seen = {}
    account_totals = {}

    for event in events:
        event_id = event["id"]
        record = (event["account"], event["amount"])

        if event_id in seen:
            if seen[event_id] != record:
                raise ValueError(f"conflicting records for id {event_id!r}")
            continue

        seen[event_id] = record
        account = record[0]
        account_totals[account] = account_totals.get(account, 0) + record[1]

    return {account: amount for account, amount in account_totals.items() if amount != 0}
