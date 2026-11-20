"""Judge trusted observations outside the process that executes candidate code."""

import json

from . import digest
from .execute import ExecutionError, execute


def probe(entry, base, candidate, work, timeout):
    source = base.get(entry.probe)
    if source is None or digest(source) != entry.probe_sha256:
        return False, {"reason": "trusted probe missing or hash mismatch"}
    try:
        observations = execute(candidate, work, "contract", "", timeout, probe=source)
    except ExecutionError as exc:
        return False, {"reason": str(exc)}
    try:
        namespace = {"__file__": entry.probe, "__name__": "_aiews_contract_judge"}
        exec(compile(source, entry.probe, "exec"), namespace)
        failures = namespace["judge"](observations)
        if not isinstance(failures, list):
            return False, {"reason": "judge must return a list of failures"}
        json.dumps(failures, allow_nan=False)
    except (Exception, SystemExit) as exc:
        return False, {"reason": f"trusted judge failed: {type(exc).__name__}"}
    return not failures, {"failures": failures}
