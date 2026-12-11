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

    # Resolve only after all incoming cancels have been resolved. Iterating this
    # acyclic graph avoids a call-stack limit on the length of cancel chains.
    pending = {event_id: len(cancels_by_target.get(event_id, ()))
               for event_id in records}
    ready = [event_id for event_id in records if pending[event_id] == 0]
    state = dict.fromkeys(records, True)
    while ready:
        event_id = ready.pop()
        event = records[event_id]
        if event["kind"] == "cancel":
            target = event["target"]
            if state[event_id]:
                state[target] = False
            pending[target] -= 1
            if pending[target] == 0:
                ready.append(target)

    balances = {}
    for event_id, event in records.items():
        if event["kind"] == "post" and state[event_id]:
            account = event["account"]
            balances[account] = balances.get(account, 0) + event["amount"]
    return {account: amount for account, amount in balances.items() if amount}
