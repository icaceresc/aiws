"""Rule-v3 registry convention, with optional trusted behavioral probes."""

import json
import re
from dataclasses import dataclass

from .gitio import GitError, OID, validate_paths

REGISTRY = "evidence/controls/"
CONTROL_ID = re.compile("[A-Za-z0-9_][A-Za-z0-9_-]{0,79}")
HASH = re.compile("[0-9a-f]{64}")


class RegistryError(ValueError):
    pass


@dataclass(frozen=True)
class Entry:
    ident: str
    test: str
    test_sha256: str
    raw: bytes
    patch: bytes
    fix_commit: str
    defect_commit: str | None
    support: dict[str, str]
    supersedes: str | None
    probe: str | None
    probe_sha256: str | None


def registry(tree):
    entries = {}
    for path, raw in tree.items():
        if not (path.startswith(REGISTRY) and path.endswith(".json")):
            continue
        ident = path[len(REGISTRY):-len(".json")]
        if not CONTROL_ID.fullmatch(ident):
            raise RegistryError(f"invalid registry path {path!r}")
        entries[ident] = entry(tree, ident)
    return entries


def entry(tree, ident):
    if not CONTROL_ID.fullmatch(ident):
        raise RegistryError("invalid control ID")
    test = f"tests/controls/test_{ident}.py"
    patch_name = f"{ident}.patch"
    try:
        raw = tree[f"{REGISTRY}{ident}.json"]
        record = json.loads(raw)
        if (
            record["id"] != ident or record["test"] != test
            or not HASH.fullmatch(record["test_sha256"]) or record["defect_patch"] != patch_name
            or not OID.fullmatch(record["fix_commit"])
        ):
            raise ValueError("invalid control metadata")
        supersedes = record.get("supersedes")
        if supersedes is not None and (not CONTROL_ID.fullmatch(supersedes) or supersedes == ident):
            raise ValueError("invalid superseded control ID")
        defect_commit = record.get("defect_commit")
        if defect_commit is not None and not OID.fullmatch(defect_commit):
            raise ValueError("invalid defect commit")
        support = record.get("support", {})
        if not isinstance(support, dict) or any(
            path.casefold().startswith(("src/", "tests/")) or not HASH.fullmatch(sha)
            for path, sha in support.items()
        ):
            raise ValueError("invalid support path or hash")
        validate_paths(support)
        probe, probe_hash = None, None
        if "contract" in record:
            contract = record["contract"]
            probe = f"evidence/contracts/{ident}.py"
            probe_hash = contract["sha256"]
            if contract["probe"] != probe or not HASH.fullmatch(probe_hash):
                raise ValueError("invalid contract metadata")
        return Entry(ident, test, record["test_sha256"], raw, tree[f"{REGISTRY}{patch_name}"],
                     record["fix_commit"], defect_commit, support, supersedes, probe, probe_hash)
    except (KeyError, ValueError, TypeError, GitError) as exc:
        raise RegistryError(f"missing or invalid registry entry/patch for {ident!r}") from exc
