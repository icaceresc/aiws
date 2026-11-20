"""Trusted checks, candidate-test admission, and independent control decisions."""

from pathlib import Path, PurePosixPath

from . import identity
from .contract import probe
from .execute import DEFAULT_TIMEOUT, assertion_failed, passed, tests, tests_lines, workspace
from . import mutate
from .rules import (cache_findings, cache_path, finding, findings_verdict, integrity, production, replay, rule_v3,
                    test_tree)
from .methods import method_names, method_source
from .registry import RegistryError, entry, registry

EXIT = {"PASS": 0, "FAIL": 1, "REVIEW": 3}


def independence(contract_stage=False):
    return {
        "in_process_stages": "tamper-evident, not tamper-proof",
        "contract_stage": contract_stage,
    }


def trusted_test_reset(base, candidate, entries, work, timeout):
    reset = test_tree(candidate, base, entries)
    details, findings = [], []
    for path, contents in sorted(base.items()):
        if not path.startswith("tests/") or cache_path(path):
            continue
        if candidate.get(path) != contents:
            findings.append(finding("FAIL", path, "trusted test file removed or changed"))
        name = PurePosixPath(path).name
        if name.startswith("test_") and name.endswith(".py"):
            result = tests(reset, work, path, timeout)
            details.append({"path": path, **result})
            if not passed(result):
                findings.append(finding("FAIL", path, "restored test module did not pass"))
    if not details:
        findings.append(finding("FAIL", "tests/", "trusted base contains no test modules"))
    return details, findings


def candidate_tests(base, candidate, entries, work, timeout):
    """New tests must be green before they become tomorrow's trusted base.

    The original ratchet still rejects changed/deleted trusted files. Candidate
    tests run additionally, with candidate test helpers and base control bytes.
    If a helper changed, run every ordinary candidate test that may import it.
    """
    proposed = registry(candidate)
    registered = {control.test for control in proposed.values()}
    changed_all = {path for path in base.keys() | candidate.keys() if path.startswith('tests/')
                   and not cache_path(path) and base.get(path) != candidate.get(path)}
    ordinary = {path: data for path, data in candidate.items()
                if path.startswith('tests/') and not cache_path(path) and path not in registered}
    changed = changed_all - registered

    def module(path):
        name = PurePosixPath(path).name
        return name.startswith('test_') and name.endswith('.py')

    selected = sorted(path for path in ordinary if module(path) and
                      (path in changed or any(not module(other) for other in changed)))
    tree = {**test_tree(candidate, base, entries), **ordinary}
    # Registered controls keep their trusted/reset path; new controls are also
    # tested by rule_v3. Unregistered control modules and helpers are admitted
    # only after executing their candidate bytes, just like ordinary tests.
    if any(not module(path) for path in changed):
        tree.update({path: data for path, data in candidate.items()
                     if path in registered and path not in base})
    details, findings = [], []
    for path in sorted(changed):
        if path.startswith('tests/controls/') and not module(path):
            findings.append(finding('FAIL', path, 'unregistered control helper changed; declare trusted support outside tests/'))
    if any(not module(path) for path in changed):
        selected = sorted(set(selected) | {path for path in registered if path in tree})
    for path in selected:
        result = tests(tree, work, path, timeout)
        details.append({'path': path, **result})
        if not passed(result):
            findings.append(finding('FAIL', path, 'candidate test module did not pass'))
    return details, findings


def contracts(entries, base, candidate, work, timeout):
    details, findings = [], []
    for ident, control in entries.items():
        if control.probe is None:
            continue
        good, result = probe(control, base, candidate, work, timeout)
        details.append({"id": ident, "probe": control.probe, "verdict": "PASS" if good else "FAIL",
                        **result})
        if not good:
            findings.append(finding("FAIL", ident, result.get("reason", "contract judge reported failures")))
    return details, findings


def error_result(result, exc):
    result["verdict"] = "FAIL"
    result["findings"].append(finding("FAIL", "verifier", f"{type(exc).__name__}: {str(exc)[:500]}"))
    return 2, result


def check(repo, base, candidate, timeout=DEFAULT_TIMEOUT):
    result = {
        "verdict": "FAIL", "candidate_commit": None, "base_commit": None,
        "stages": [], "findings": [], "independence": independence(), "contract_coverage": [],
        **identity(),
    }
    try:
        result["base_commit"] = repo.resolve(base)
        result["candidate_commit"] = repo.resolve(candidate)
        base = repo.tree(result["base_commit"])
        candidate = repo.tree(result["candidate_commit"])
        entries = registry(base)
        with workspace() as work:
            work = Path(work)
            stages = (
                ("rule_v3", rule_v3, (base, candidate, entries, repo, result["candidate_commit"])),
                ("trusted_test_reset", trusted_test_reset, (base, candidate, entries)),
                ("contract", contracts, (entries, base, test_tree(candidate, base, entries))),
                ("candidate_tests", candidate_tests, (base, candidate, entries)),
            )
            for name, stage, sources in stages:
                details, findings = stage(*sources, work, timeout)
                result["stages"].append({
                    "name": name, "verdict": findings_verdict(findings), "details": details,
                })
                result["findings"].extend(findings)
                if name == "contract":
                    result["independence"] = independence(bool(details))
                    result["contract_coverage"] = [
                        {key: item[key] for key in ("id", "probe", "verdict")} for item in details
                    ]
        result["verdict"] = findings_verdict(result["findings"])
        return EXIT[result["verdict"]], result
    except Exception as exc:
        return error_result(result, exc)


def mutation_checks(inputs, work, test, timeout, literals, method=None):
    """Run the control (or one method) once per literal with that literal mutated in the production sources.

    Every run is guarded (runner `tests-lines`: writes, tree reads, processes, sockets are denied). The guarded
    test must pass on the unmodified tree before the mutations and again after them; otherwise no row can pin
    (a test that depends on the guard's absence, on state or on run order is not a behavioural control)."""
    rows = []
    sources = production(inputs)
    baseline, _ = tests_lines(inputs, work, test, timeout, method=method)
    if not passed(baseline):
        return [{'literal': literal, 'kind': None, 'occurrences': 0, 'result': 'untrusted_baseline',
                 'counts': baseline} for literal in literals]
    for literal in literals:
        kind, occurrences, changed = mutate.mutate(sources, literal)
        row = {'literal': literal, 'kind': kind, 'occurrences': occurrences}
        if not changed:
            row['result'] = 'not_mutated'
        else:
            try:
                for path, data in changed.items():
                    compile(data, path, 'exec')
            except (SyntaxError, ValueError):
                row['result'] = 'invalid_mutation'
            else:
                counts, lines = tests_lines({**inputs, **changed}, work, test, timeout, method=method)
                row['counts'] = counts
                row['assertion_lines'] = lines
                row['result'] = ('survived' if passed(counts) else
                                 'killed_by_assertion' if assertion_failed(counts) else 'killed_by_error')
        rows.append(row)
    rerun, _ = tests_lines(inputs, work, test, timeout, method=method)
    if not passed(rerun):
        for row in rows:
            row['result'] = 'untrusted_rerun'
    return rows


def control_check(repo, commit, ident, timeout=DEFAULT_TIMEOUT, methods=None, mutations=None):
    result = {
        "verdict": "FAIL", "control_id": ident, "test_path": None, "test_sha256": None,
        "commit": None, "passes_on_commit": False, "replay_fails_on_defect": False,
        "findings": [], **identity(),
    }
    if methods is not None:
        result['methods'] = []
    if mutations is not None:
        result['mutation_rule'] = mutate.RULE
    try:
        if mutations is not None:
            mutations = mutate.literal_list(mutations)
        result["commit"] = repo.resolve(commit)
        tree = repo.tree(result["commit"])
        try:
            control = entry(tree, ident)
        except RegistryError as exc:
            result["findings"].append(finding("FAIL", ident, str(exc)))
            return 1, result
        result.update(test_path=control.test, test_sha256=control.test_sha256)
        if problem := integrity(control, tree):
            result["findings"].append(finding("FAIL", ident, problem))
            return 1, result
        result['findings'].extend(cache_findings(tree))
        if methods is not None:
            return method_checks(repo, result, tree, control, methods, timeout, mutations)
        inputs = test_tree(tree, tree, {ident: control})
        with workspace() as work:
            work = Path(work)
            on_commit = tests(inputs, work, control.test, timeout)
            result["control_test"] = on_commit
            result["passes_on_commit"] = passed(on_commit)
            if result["passes_on_commit"]:
                verdict, details = replay(control, inputs, work, timeout, repo, result["commit"], trusted_probe=tree)
                result["replay"] = details
                result["replay_fails_on_defect"] = verdict == "PASS"
                if verdict != "PASS":
                    detail = details.get("reason", "control did not fail by assertion on the defect")
                    result["findings"].append(finding(verdict, ident, detail))
            else:
                result["findings"].append(finding("FAIL", ident, "control did not pass on commit"))
            if mutations is not None and result["passes_on_commit"]:
                result["mutations"] = mutation_checks(inputs, work, control.test, timeout, mutations)
            if control.probe is not None:
                details, findings = contracts({ident: control}, tree, inputs, work, timeout)
                result["contract"] = details
                result["findings"].extend(findings)
        result["verdict"] = findings_verdict(result["findings"])
        return EXIT[result["verdict"]], result
    except Exception as exc:
        return error_result(result, exc)


def method_checks(repo, result, tree, control, methods, timeout, mutations=None):
    names = method_names(methods)
    for name in names:
        method_source(tree[control.test].decode('utf-8'), name)
    inputs = test_tree(tree, tree, {control.ident: control})
    with workspace() as work:
        work = Path(work)
        for name in names:
            on_commit = tests(inputs, work, control.test, timeout, method=name)
            good = passed(on_commit)
            verdict, details = ('FAIL', {})
            if good:
                verdict, details = replay(control, inputs, work, timeout, repo, result['commit'],
                                          trusted_probe=tree, method=name)
            specific = verdict == 'PASS'
            label = 'PASS' if good and specific else (
                'non_specific' if good and (details.get('ran', 0) > 0 and passed(details)
                                            or 'non_specific' in details.get('reason', '')) else verdict)
            row = {'name': name, 'passes_on_commit': good, 'fails_on_defect': specific, 'verdict': label,
                   'control_test': on_commit, 'replay': details}
            if mutations is not None and good:
                row['mutations'] = mutation_checks(inputs, work, control.test, timeout, mutations, method=name)
            result['methods'].append(row)
            if label != 'PASS':
                result['findings'].append(finding('REVIEW' if verdict == 'REVIEW' else 'FAIL', name,
                                                  details.get('reason', label)))
        if control.probe is not None:
            details, findings = contracts({control.ident: control}, tree, inputs, work, timeout)
            result['contract'] = details
            result['findings'].extend(findings)
    result['passes_on_commit'] = all(row['passes_on_commit'] for row in result['methods'])
    result['replay_fails_on_defect'] = all(row['fails_on_defect'] for row in result['methods'])
    result['verdict'] = findings_verdict(result['findings'])
    return EXIT[result['verdict']], result
