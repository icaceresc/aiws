"""Verify exact commit IDs and advance a target ref with compare-and-swap."""

import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from . import identity
from .gitio import ref_key
from .rules import finding
from .verify import EXIT, check, error_result, independence


def branch_ref(repo, branch):
    ref = f"refs/heads/{branch}"
    repo.git("check-ref-format", ref)
    branches = repo.git("for-each-ref", "--format=%(refname)%00%(symref)", "refs/heads/").stdout
    found = False
    for line in branches.split(b"\n"):
        if not line:
            continue
        existing, symbolic = line.decode("utf-8").split("\0", 1)
        if existing != ref and ref_key(existing) == ref_key(ref):
            raise ValueError(f"noncanonical ref {ref!r} aliases existing branch {existing!r}")
        if existing == ref:
            if symbolic:
                raise ValueError(f"noncanonical ref {ref!r} is a symbolic branch")
            found = True
    if not found:
        raise ValueError(f"noncanonical ref {ref!r} is not an existing branch")
    return ref


def write_receipt(directory, result):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"integration-{uuid4().hex}.json"
    receipt = {**result, "time": datetime.now(timezone.utc).isoformat()}
    with path.open("x", encoding="utf-8") as stream:
        json.dump(receipt, stream, indent=2, allow_nan=False)
        stream.write("\n")
    return str(path.resolve())


def update_problem(repo, old, base, candidate, ref):
    if not repo.is_ancestor(old, candidate):
        return finding("FAIL", ref, "target update is not a fast-forward")
    if base != old and not repo.is_ancestor(base, candidate):
        return finding("REVIEW", ref, "trusted base is outside candidate history")
    for anchor in sorted({old, base}):
        if repo.git("rev-list", "--merges", "--max-count=1", f"{anchor}..{candidate}").stdout:
            return finding("REVIEW", ref, "target update requires linear history from both target and trusted base")
    return None


def integrate(repo, target, candidate, base, receipts, timeout):
    result = {
        "verdict": "FAIL", "candidate_commit": None, "base_commit": None,
        "target_ref": None, "target_old_commit": None, "integrated": False,
        "findings": [], "stages": [], "independence": independence(), "contract_coverage": [],
        **identity(),
    }
    try:
        target_ref = branch_ref(repo, target)
        result["target_ref"] = target_ref
        old = repo.resolve(target_ref)
        result["target_old_commit"] = old
        trusted = old if base is None else repo.resolve(base)
        candidate = repo.resolve(candidate)
        result.update(base_commit=trusted, candidate_commit=candidate)
        problem = update_problem(repo, old, trusted, candidate, target_ref)
        if problem:
            result["verdict"] = problem["level"]
            result["findings"].append(problem)
            code = EXIT[result["verdict"]]
        else:
            code, checked = check(repo, trusted, candidate, timeout)
            result.update(checked)
            if (
                (code == 0) != (result["verdict"] == "PASS")
                or code == 0 and (result["candidate_commit"], result["base_commit"]) != (candidate, trusted)
            ):
                raise ValueError("verifier result does not match the requested commits or exit status")
    except Exception as exc:
        code, result = error_result(result, exc)
    try:
        if receipts is not None:
            # Record the decision before mutation so receipt I/O failure refuses it.
            # The command's response reports whether the subsequent CAS succeeded.
            decision = {key: value for key, value in result.items() if key != "integrated"}
            result["receipt"] = write_receipt(receipts, decision)
        if code == 0:
            repo.git("update-ref", "--no-deref", result["target_ref"], result["candidate_commit"],
                     result["target_old_commit"])
            result["integrated"] = True
        return code, result
    except Exception as exc:
        return error_result(result, exc)
