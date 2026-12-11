def settle(events):
    records = {}
    for event in events:
        event_id = event["id"]
        if event_id in records and records[event_id] != event:
            raise ValueError(f"conflicting records for id {event_id!r}")
        records[event_id] = event

    cancels_by_target = {}
    for event in records.values():
        if event["kind"] == "cancel":
            cancels_by_target.setdefault(event["target"], []).append(event["id"])

    # A record is active exactly when every cancel targeting it is inactive.
    # The validated target graph is acyclic, so recursive evaluation terminates.
    # Resolve from leaves upward with a DFS state map to handle forward references.
    state = {}
    def resolve(event_id):
        if event_id in state:
            return state[event_id]
        incoming = cancels_by_target.get(event_id, ())
        result = not any(resolve(cancel_id) for cancel_id in incoming)
        state[event_id] = result
        return result

    balances = {}
    for event_id, event in records.items():
        if event["kind"] == "post" and resolve(event_id):
            account = event["account"]
            balances[account] = balances.get(account, 0) + event["amount"]
    return {account: amount for account, amount in balances.items() if amount}
