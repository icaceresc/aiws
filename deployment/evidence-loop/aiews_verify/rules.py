"""The rule-v3 ratchet and assertion-based defect replay."""

import re
import tempfile
from pathlib import Path
from unicodedata import normalize

from . import digest
from .contract import probe
from .execute import assertion_failed, passed, tests
from .gitio import GitError, git, git_env, validate_paths
from .registry import RegistryError, registry

SOURCE_PREFIX = "src/"
SPECIAL_MODES = re.compile(rb"(?m)^(?:old mode|new mode|deleted file mode|new file mode|index .*?) (?:120000|160000)\r?$")


def findings_verdict(findings):
    levels = {item["level"] for item in findings}
    return "FAIL" if "FAIL" in levels else "REVIEW" if "REVIEW" in levels else "PASS"


def finding(level, ident, detail):
    return {"level": level, "id": ident, "detail": detail}


def production(tree):
    return {path: blob for path, blob in tree.items() if path.startswith(SOURCE_PREFIX) and not cache_path(path)}


def cache_path(path):
    parts = path.casefold().split('/')
    return bool({'__pycache__', '.pytest_cache'} & set(parts)) or parts[-1].endswith(('.pyc', '.pyo'))


def cache_findings(tree):
    return [finding('FAIL', path, 'interpreter cache committed under tests/')
            for path in sorted(tree) if path.casefold().startswith('tests/') and cache_path(path)]


def import_names(path):
    # Fixture code may add a subdirectory of the export to sys.path.
    # Reserve each importable segment as a potential root.
    *directories, filename = path.split("/")
    folded = filename.casefold()
    stem = folded.split(".", 1)[0]
    if folded.endswith((".py", ".pyc", ".pyd", ".so")) and stem not in {"__init__", "__main__"}:
        directories.append(stem)
    return {normalize("NFKC", part).casefold() for part in directories if part.isidentifier()}


def support_problem(control, tree):
    source_roots = {"src"}
    for path in production(tree):
        source_roots.update(import_names(path[len(SOURCE_PREFIX):]))
    for path, sha in control.support.items():
        if path not in tree or digest(tree[path]) != sha:
            return f"trusted support file missing or changed: {path}"
        if import_names(path) & source_roots:
            return f"production source shadows the trusted support namespace: {path}"
    return None


def test_tree(candidate, trusted, entries):
    support = {path for entry in entries.values() for path in entry.support if path in trusted}
    reserved = {"tests"}
    for path in support:
        reserved.update(import_names(path))
    return {
        **{path: blob for path, blob in production(candidate).items()
           if not import_names(path[len(SOURCE_PREFIX):]) & reserved},
        **{path: blob for path, blob in trusted.items()
           if (path.startswith("tests/") or path in support) and not cache_path(path)},
    }


def patch_targets(numstat):
    rows = iter(numstat.split(b"\0")[:-1])
    targets = set()
    for row in rows:
        _, _, rel = row.split(b"\t", 2)
        if rel:
            targets.add(rel.decode("utf-8"))
        else:  # Git emits two additional NUL-delimited paths for a rename or copy.
            targets.update((next(rows).decode("utf-8"), next(rows).decode("utf-8")))
    validate_paths(targets)
    return targets


def apply_defect(entry, tree, work):
    # Apply only to the named sources in a standalone directory. This avoids both
    # the enclosing repository's Git configuration and candidate .gitattributes.
    with tempfile.TemporaryDirectory(prefix="patch-", dir=work) as directory:
        directory = Path(directory)
        dest = directory / "src"
        dest.mkdir()
        env = git_env()
        env["GIT_CEILING_DIRECTORIES"] = directory.as_posix()
        stat = git(dest, "apply", "--numstat", "-z", "-", data=entry.patch, check=False, env=env)
        if stat.returncode:
            return "FAIL", "invalid or empty defect patch", None
        try:
            targets = patch_targets(stat.stdout)
        except (ValueError, StopIteration, GitError):
            return "FAIL", "invalid defect patch paths", None
        if targets and all(cache_path(path) for path in targets):
            return 'FAIL', 'non_specific: defect patch changes only interpreter caches', None
        if not targets or SPECIAL_MODES.search(entry.patch) or any(
            not path.startswith(SOURCE_PREFIX) and not cache_path(path)
            or any(part.casefold() == ".gitattributes" for part in path.split("/"))
            for path in targets
        ):
            return "FAIL", "defect patch must change regular production sources only under src/", None
        ignored = sorted(path for path in targets if cache_path(path))
        targets -= set(ignored)
        for rel in sorted(targets):
            if rel in tree:
                path = dest / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(tree[rel])
        result = git(dest, "apply", "--whitespace=nowarn", *(f'--exclude={path}' for path in ignored),
                     "-", data=entry.patch, check=False, env=env)
        if result.returncode:
            return "REVIEW", "stale defect patch does not apply", None
        patched = tree.copy()
        for rel in sorted(targets):
            path = dest / rel
            if path.is_symlink() or (path.exists() and not path.is_file()):
                return "FAIL", "defect replay created a non-regular file", None
            if not path.exists():
                patched.pop(rel, None)
                continue
            data = path.read_bytes()
            patched[rel] = data
        if patched == tree:
            return "REVIEW", "defect patch made no source change", None
    return "PASS", None, patched


def replay(entry, tree, work, timeout, repo, commit, trusted_probe=None, method=None):
    try:
        fix = repo.resolve(entry.fix_commit)
        defect = repo.resolve(entry.defect_commit or f"{fix}^")
        if defect == fix or not repo.is_ancestor(defect, fix) or not repo.is_ancestor(fix, commit):
            return "FAIL", {"reason": "recorded defect and fix must be ancestors of the checked commit"}
        fixed_sources = production(repo.tree(fix))
        defect_sources = production(repo.tree(defect))
    except GitError:
        return "FAIL", {"reason": "recorded fix or defect commit is unavailable"}
    verdict, reason, historical = apply_defect(entry, fixed_sources, work)
    if verdict != "PASS" or historical != defect_sources:
        return "FAIL", {"reason": reason if verdict == "FAIL" else
                        "patch does not restore the complete recorded defect sources"}

    verdict, reason, patched = apply_defect(entry, tree, work)
    if verdict != "PASS":
        return verdict, {"reason": reason}
    if problem := support_problem(entry, patched):
        return "FAIL", {"reason": problem}
    for rel, data in production(patched).items():
        if rel.endswith(".py") and tree.get(rel) != data:
            try:
                compile(data, rel, "exec")
            except (SyntaxError, ValueError):
                return "FAIL", {"reason": f"replayed source is invalid Python: {rel}"}
    result = tests(patched, work, entry.test, timeout, method=method)
    if not assertion_failed(result):
        return "FAIL", result
    changed = sorted(path for path in fixed_sources.keys() | defect_sources.keys()
                     if fixed_sources.get(path) != defect_sources.get(path))
    if len(changed) > 1:
        fixed_tree = {**{path: data for path, data in tree.items() if not path.startswith(SOURCE_PREFIX)},
                      **fixed_sources}
        fixed_result = tests(fixed_tree, work, entry.test, timeout, method=method)
        if not passed(fixed_result):
            return "FAIL", {**result, "recorded_fix": fixed_result,
                            "reason": "control did not pass on the recorded multi-file fix"}
        isolated = []
        for path in changed:
            partial = fixed_tree.copy()
            if path in defect_sources:
                partial[path] = defect_sources[path]
            else:
                partial.pop(path)
            counts = tests(partial, work, entry.test, timeout, method=method)
            isolated.append({"path": path, **counts})
            if not assertion_failed(counts):
                return "FAIL", {**result, "isolated_replays": isolated,
                                "reason": f"control did not fail by assertion on isolated replay of {path}"}
        result["isolated_replays"] = isolated
    if trusted_probe is not None and entry.probe is not None:
        good, details = probe(entry, trusted_probe, patched, work, timeout)
        result["contract_on_defect"] = details
        if good or not details.get("failures"):
            result["reason"] = "declared contract did not independently reject the replayed defect"
            return "FAIL", result
    return "PASS", result


def integrity(entry, tree):
    test = tree.get(entry.test)
    if test is None or digest(test) != entry.test_sha256:
        return "control file removed or changed"
    if entry.probe is not None:
        probe = tree.get(entry.probe)
        if probe is None or digest(probe) != entry.probe_sha256:
            return "contract probe removed or changed"
    return support_problem(entry, tree)


def rule_v3(base, candidate, trusted_entries, repo, commit, work, timeout):
    findings, details = cache_findings(candidate), []
    try:
        proposed = registry(candidate)
    except RegistryError as exc:
        return details, [finding("FAIL", "registry", str(exc))]
    new_ids = proposed.keys() - trusted_entries.keys()
    replacements = {proposed[ident].supersedes for ident in new_ids}
    restored = test_tree(candidate, base, trusted_entries)
    for ident, trusted in trusted_entries.items():
        other = proposed.get(ident)
        if other is None or (trusted.raw, trusted.patch) != (other.raw, other.patch):
            level = "REVIEW" if ident in replacements else "FAIL"
            findings.append(finding(level, ident, "trusted entry or defect patch removed or changed"))
        if problem := integrity(trusted, base) or integrity(trusted, candidate):
            findings.append(finding("FAIL", ident, problem))
            continue
        result = tests(restored, work, trusted.test, timeout)
        details.append({"id": ident, "check": "control_on_candidate", **result})
        if not passed(result):
            findings.append(finding("FAIL", ident, "trusted control did not pass"))
    for ident in sorted(new_ids):
        new = proposed[ident]
        if problem := integrity(new, candidate) or support_problem(new, base):
            findings.append(finding("FAIL", ident, problem))
            continue
        control_tree = {**restored, **{path: base[path] for path in new.support},
                        new.test: candidate[new.test]}
        result = tests(control_tree, work, new.test, timeout)
        details.append({"id": ident, "check": "new_control_on_candidate", **result})
        if not passed(result):
            findings.append(finding("FAIL", ident, "new control did not pass"))
            continue
        verdict, replay_details = replay(new, control_tree, work, timeout, repo, commit)
        details.append({"id": ident, "check": "replay_defect", "verdict": verdict, **replay_details})
        if verdict != "PASS":
            detail = replay_details.get("reason", "control did not fail by assertion on the defect")
            findings.append(finding(verdict, ident, detail))
    return details, findings
