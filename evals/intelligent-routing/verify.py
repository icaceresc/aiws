"""Check saved JP-092-R execution evidence; does not grade semantic decisions."""

import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8-sig"))


def main(historical=False):
    cases = read("cases.json")
    ids = [f"R{i:02}" for i in range(1, 13)]
    assert [x["id"] for x in cases] == ids
    evidence = read("continuation-runtime.json")
    raw_cases = (HERE / "cases.json").read_text(encoding="utf-8").encode()
    assert hashlib.sha256(raw_cases).hexdigest() == evidence["freeze"]["cases_sha256"]
    records = {x["label"]: x for x in evidence["records"]}
    for variant in ("baseline", "candidate"):
        responses = read(f"{variant}-decisions.json")
        assert [x["id"] for x in responses] == ids
        for row in responses:
            assert all(isinstance(row.get(key), str) and row[key].strip() for key in (
                "action", "agent_model_effort", "session", "authority_permissions",
                "verification", "recovery", "rationale", "evidence"))
        assert records[variant]["launch"]["launch"]["effective"] == {
            "agent": "claude", "model": "claude-haiku-5-5", "effort": "low"}
    assert records["codex"]["launch"]["launch"]["effective"] == {
        "agent": "codex", "model": "gpt-6-luna", "effort": "low"}
    if historical:
        snapshot = records["candidate"]["packet_verbatim"].split("\nPOLICY:\n", 1)[1].split("\nSCENARIOS:\n", 1)[0].rstrip("\n") + "\n"
        assert hashlib.sha256(snapshot.encode()).hexdigest() == records["candidate"]["policy_sha256"], "stored historical policy differs from evaluated packet"
    else:
        current = (ROOT / "skills/aiws-orchestration/references/worker-routing.md").read_text(encoding="utf-8").encode()
        assert hashlib.sha256(current).hexdigest() == records["candidate"]["policy_sha256"], "candidate policy changed after evaluation; use --historical to verify the preserved earlier experiment, not current behavior"
    assert records["baseline"]["policy_sha256"] == evidence["freeze"]["baseline_sha256"]
    for record in records.values():
        assert record["launch"]["turnStart"] == "observed"
        assert record["launch"]["launch"]["requested"] == record["launch"]["launch"]["effective"]
        assert record["resource_final"]["releaseState"] == "released"
        assert record["observation_final"]["status"] == "exited"
        assert record["dispatch_final"]["status"] == "completed"
        assert any(block["type"] == "tool-call" for msg in record["transcript"]["transcript"]["messages"] for block in msg["blocks"])
    fixture = evidence["codex_fixture"]["records"]
    units = {}
    for row in fixture:
        units[row["item"]] = units.get(row["item"], 0) + row["units"]
    assert read("codex-result.json") == {
        "total_units": sum(row["units"] for row in fixture),
        "total_value": sum(row["units"] * row["unit_price"] for row in fixture),
        "units_by_item": units,
    }
    assert read("codex-first-result.json")["total_value"] != read("codex-result.json")["total_value"]
    assert records["codex-correction"]["followup_of"] == records["codex"]["dispatch_id"]
    old_messages = records["codex"]["transcript"]["transcript"]["messages"]
    new_messages = records["codex-correction"]["transcript"]["transcript"]["messages"]
    def session_ids(messages):
        return {match for msg in messages for block in msg["blocks"] if block["type"] == "text"
                for match in re.findall(r"Your Orca session ID is: (\S+)", block["text"])}
    assert len(session_ids(old_messages)) == 1
    assert session_ids(old_messages) == session_ids(new_messages)
    assert old_messages[0]["id"] == new_messages[0]["id"], "reused transcript must retain original task context"
    grades = read("assessment.json")
    assert [x["id"] for x in grades["cases"]] == ids
    assert all(row[key] in {"PASS", "PARTIAL", "FAIL"} for row in grades["cases"] for key in ("baseline", "candidate"))
    print("PASS: frozen inputs/policies, 24 decision shapes, real tool execution, matched launches, completed/released resources, computed Codex artifact")
    print("Semantic judgments (manual):", {v: {s: sum(x[v] == s for x in grades["cases"]) for s in ("PASS", "PARTIAL", "FAIL")} for v in ("baseline", "candidate")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--historical", action="store_true", help="verify preserved JP-092-R policy from its recorded packet instead of the evolved current policy")
    main(historical=parser.parse_args().historical)
