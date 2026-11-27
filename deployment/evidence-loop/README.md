## Evidence Loop verifier

Run the verifier from this directory with Python 3.13 and Git. Use it only with disposable synthetic repositories.

```powershell
py -3.13 -B -m aiews_verify --version
py -3.13 -B -m aiews_verify check --repo R --base trusted --candidate proposed --out result.json
py -3.13 -B -m aiews_verify integrate --repo R --target protected --candidate proposed --receipts receipts
py -3.13 -B -m aiews_verify install-hook --bare R.git --protect protected
py -3.13 -B -m aiews_verify control-check --repo R --commit trusted --control refund
py -3.13 -B -m aiews_verify control-check --repo R --commit trusted --control refund --methods test_tenant,test_envelope
py -3.13 -B -m aiews_verify control-check --repo R --commit trusted --control refund --methods test_tenant --mutations '["oak-corner", "/v2/refunds"]'
```

### Live loop (0.9.400): controls act while agents work

Before 0.9.400 the verifier ran in CI and at the pre-receive gate: a fixed error that came back was caught after the
push. The live loop runs the same `check` on work that is not committed yet:

```powershell
py -3.13 -B -m aiews_verify live-check --repo R --worktree    # registered controls on the working tree
py -3.13 -B -m aiews_verify live-check --repo R --staged      # ... on the index (what a commit would record)
py -3.13 -B -m aiews_verify install-precommit --repo R        # opt R into the pre-commit gate
```

- **Candidate without side effects.** HEAD is the trusted base; the candidate is a commit object built from the index
  or, for the working tree, from a temporary index (`git add -A` with the user's own Git configuration, so line
  endings and ignores match a real commit). Git writes the new objects only; no ref, index or file of R changes.
- **Same decision as CI.** `check(HEAD, candidate)`: trusted tests reset, registered controls, contract probes and
  new-test admission. SKIP (exit 0) without `evidence/controls/` at HEAD or when nothing changed.
- **Cache.** Results are cached by (HEAD, candidate tree, verifier digest): an unchanged tree is never checked twice.
  Verifier errors are not cached.
- **Pre-commit gate (any agent).** `install-precommit` writes `.git/hooks/pre-commit` (never over a hook it did not
  write, never under `core.hooksPath`). FAIL refuses the commit; REVIEW passes (the Human decides at integration); a
  missing verifier or a verifier error lets the commit through with a warning (CI and pre-receive still check). The
  AIEWS guard denies `--no-verify` and deleting `.git/hooks/*`, so an agent cannot skip it with a flag.
- **Turn end (agent hooks).** The `aiews-continuity` plugin ships this package as `hooks/aiews_verify/`. In a
  repository with `evidence/controls/`, Claude Code and Codex (`aiews_hook.py stop`) and Antigravity (`live-stop`)
  run `live-check --worktree` and give the agent a FAIL once per tree (`AIEWS-LIVE <tree>` marker), before it
  commits. The turn end waits at most 6 s; a longer check goes on in the background and fills the cache, and the
  next turn end reports it. Elsewhere it costs one directory test. `AIEWS_LIVE_LOOP=off` pauses it. OpenCode has the
  pre-commit gate only.
- **Where it writes.** From a source checkout: `scratch/live-loop/` (cache, temporary indexes). Installed in the
  plugin: `<AIEWS_HOME>/live-loop/` (default `~/.aiews/live-loop/`; also its test exports). A FAIL that may come from
  the machine (a timeout, a child without a result) is not cached; one check per tree runs at a time.
- **`commit -a` and `commit <path>`.** Git hands the pre-commit hook a temporary index for these; the gate checks
  that index (`GIT_INDEX_FILE`), the state actually being committed.

Version `0.9.400` adds the live loop (`live.py`); `check`, `integrate` and the pre-receive gate are unchanged.

Exit codes are 0 for PASS, 1 for FAIL, 3 for REVIEW, and 2 for usage or verifier errors. Each verification result identifies the resolved commits, verifier version, package digest, and per-file hashes. The package digest is SHA-256 of the UTF-8 JSON map of source filenames to SHA-256 hashes, with sorted keys. Use `--timeout SECONDS` to set the child timeout for `check`, `control-check`, and `integrate`. The default is 60 seconds per child. Scratch directories are disposable and created under `scratch/` in the verifier workspace. `AIEWS_TEST_WORK` can select a subdirectory there.

Version `0.9.203` (JP-AIEWS-09203) changes only scratch cleanup: on Windows a just-exited child can hold its run
directory for a moment (`WinError 32`), so the verifier retries removal for about three seconds before reporting a
verifier error. Verdict rules, receipts and the JP-12 results are unchanged.

Version `0.9.202rc2` (JP-AIEWS-09202-11) adds `--mutations`, a JSON list of at most 64 distinct claim literals
(rule `aiews-mutation-v1`). For each literal the verifier inserts a mark inside every occurrence in the `src/` sources
(string tokens and f-string parts, equal integers; docstrings and identifiers are never changed) and re-runs the
control or the selected method. These runs use runner mode `tests-lines`: a PEP 578 audit hook denies writes, reads of
the exported tree, directory changes, processes, sockets, native code and object-graph introspection while the tests
run (declared limit: writes through `os.open` are not denied), and the runner reports the control-file lines whose own test-function frame raised an AssertionError. A guarded
baseline run must pass before the mutations and a guarded re-run after them (otherwise every row is
`untrusted_baseline` / `untrusted_rerun`). Each row reports `kind` (`string`, `number`, `name`, `absent`),
`occurrences`, `result` (`killed_by_assertion`, `killed_by_error`, `survived`, `not_mutated`, `invalid_mutation`) and
`assertion_lines`; the result carries `mutation_rule`. Without `--mutations` the output shape is unchanged.

Version `0.9.202rc1` adds optional per-method receipts. `--methods` is a comma-separated list of distinct names matching `[A-Za-z_][A-Za-z0-9_]{0,99}` and starting with `test_`; each must occur exactly once as a direct method of a top-level class in the committed control file. Each method runs alone in a fresh child on the checked commit and on the replayed defect. A method's receipt contains `name`, `passes_on_commit`, `fails_on_defect` and `verdict`, with diagnostic counts. A test that passes on the defect is `non_specific`; errors, skips and expected failures never establish specificity. All requested methods must PASS for overall PASS; ordinary FAIL/REVIEW semantics and declared contract checks remain in effect. Existing multi-file replay checks also apply per selected method. Without `--methods`, the original module-level receipt has no `methods` field. Names ambiguous across classes, decorated methods/classes, assignments to selected method names and dynamically generated methods are conservatively refused. The runner binds the selected function code object, declaring class/module, first line and filename to the compiled AST node before and after execution.

Async tests require `unittest.IsolatedAsyncioTestCase`; plain `TestCase` coroutine methods are refused before they can record a vacuous pass. Async generator tests are refused because neither unittest case type executes their bodies. A synchronous test returning an unawaited coroutine or async generator is also refused, including on `IsolatedAsyncioTestCase`. These checks apply to module admission and explicit method selection; valid isolated coroutine tests execute and retain the same positive/negative requirements.


Control trees and trusted-test reset exclude interpreter caches: any path component named `__pycache__` or `.pytest_cache`, or a filename ending in `.pyc` or `.pyo` (case-insensitive). Caches the candidate still contains or adds under `tests/` are a FAIL finding. A candidate removing legacy base caches can pass; exports and trusted reset ignore base caches, allowing repair through the gate. Defect snapshot comparisons and replay ignore caches; a patch containing only cache changes fails with `non_specific`. In a mixed patch, cache entries are excluded from application and only production source changes establish specificity. Regular-source restrictions and the complete recorded-defect comparison remain enforced.

For an isolated call from a source checkout, invoke the **absolute path** of `experimental/aiews/aiews_verify/__main__.py` with `py -3.13 -I -S -B`, followed by the command and arguments. This works without installation because the entry point locates its package. Python's `-I` omits the working directory and ignores `PYTHONPATH`, so `-I -m aiews_verify` requires the package to be importable in that interpreter's isolated environment.

### Verification and integration

1. Use the trusted base's rule-v3 registry, control bytes, support files, and probe hashes. A changed or removed entry requires REVIEW when a valid new control supersedes it. An unsuperseded change fails. A newly registered control must pass on the candidate and fail by assertion on its replayed defect. A replay must first restore the complete recorded production snapshot from before the fix. A patch that proves the original reversal but no longer applies to the checked commit requires REVIEW.
2. Export regular Git files by object ID. Fixture production files belong under `src/`. Restore the base's `tests/` and declared support files byte for byte. Trust inputs outside `tests/` must have an explicit hash-pinned support declaration. The verifier omits other candidate paths from the execution tree. A production path that shares an importable directory or module name at any depth with declared support is rejected. This conservative rule also covers trusted tests that add a support subdirectory to the import path. The runner loads stdlib `unittest` before the export enters the import path, counts test events in private state, and checks the stdlib and its own result recorder before and after execution. An empty run, skip, expected failure, unexpected success, test error, or assertion failure fails the check.
3. For each base entry with a contract, execute the probe's `collect()` in an isolated child with the candidate tree available. Put imports of fixture application modules **inside** `collect()`. The verifier loads the trusted probe and calls `judge(observations)` without adding the candidate export to its import path. The judge owns input-shape checks and behavioral assertions and returns a list of failures. A child failure, timeout, missing or malformed message, extra bytes, or JSON result over 1 MB fails. Child stdout and stderr are discarded. New probes become active when their registering commits are selected as trusted bases.
4. The `candidate_tests` stage runs new or changed unregistered `tests/**/test_*.py` modules, including `tests/controls/`, from the candidate in fresh isolated children with candidate helpers. Registered controls retain the trusted reset and registry replay checks. New or changed unregistered control helpers are refused (put trusted support outside `tests/`). A helper or initializer change anywhere under `tests/` triggers all test modules, including registered controls with trusted bytes; new registered controls use their registered candidate bytes. Unregistered added controls must pass before becoming trusted base tests. Failures, errors, skips, expected failures, zero tests and runner errors refuse admission, so a failing added test cannot become the next trusted base. This adds to the ratchet and trusted-test reset: it never authorizes an edit to existing trusted tests. It is used by `check`, `integrate` and the pre-receive gate through their shared verification path.

Registry files are `evidence/controls/<id>.json` and `evidence/controls/<id>.patch`. The JSON holds `id`, `test` (`tests/controls/test_<id>.py`), `test_sha256`, `defect_patch` (`<id>.patch`), `fix_commit` (full SHA), optional `supersedes`, and optional `contract` with `probe` (`evidence/contracts/<id>.py`) and `sha256`. The optional `support` object maps repository-relative paths outside `src/` and `tests/` to SHA-256 hashes. A newly registered control can pin existing base support files. Keep support import names distinct from production namespaces.

The patch reverses all `src/` changes between the recorded defect and fix commits. The defect defaults to the fix's parent. For a fix spanning more than one commit, set `defect_commit` to the full pre-fix ancestor SHA. `control-check` uses the explicitly trusted commit for the registry, test, patch, support, and optional probe. It requires the control to pass on the checked commit and fail by assertion on the proven defect replay. A multi-file fix also requires a passing control on the recorded fix and an assertion failure when each changed file is reverted individually from that fix. This catches controls that cover only one side of a bundled change. It also refuses a fix whose regression only manifests when files are reverted together, or whose isolated replay fails to import. When a contract is declared, its judge must also accept the checked commit and reject the full replay through a behavioral finding. The verifier runs independently of Agent Memory.

`integrate` checks the exact candidate SHA against the existing target SHA by default. It requires a fast-forward and linear history from both the current target and any explicit trusted base. A merge anywhere in either commit range requires REVIEW. It compares the old target SHA when updating the ref. Use a bare repository or keep the target branch unoccupied in a worktree, since the command advances the ref directly. An optional receipt records the pre-update decision and timestamp. The command's `integrated` field confirms whether the ref update succeeded, including when the target moved during verification.

`install-hook` explicitly installs a shell pre-receive hook in a lab bare repository with an existing trusted target branch. It uses the absolute interpreter and verifier paths. The protected branch uses the same linear-history and verification checks as `integrate` and rejects deletions. Both entry points require the exact canonical branch spelling. The hook also rejects case variants and detected ref aliases, regardless of the platform. Ordinary unrelated pushes proceed through Git. If Python is unavailable, the shell permits an unrelated portable ASCII ref whose spelling and local ref identity are distinct. It refuses protected or ambiguous updates. The hook reads the quarantined Git objects from the receive operation, so it works with ordinary local `git push`.

`python -I` and process separation are **not a security sandbox**. Only fixture candidate code is executed. Run untrusted code in an appropriate isolated environment. A same-account actor can edit a local hook. The gate prevents omission and error, and a malicious same-account actor can bypass it. GitHub enforces nothing here.

The two unittest stages are tamper-evident at best because candidate source executes inside the test interpreter. The process-separated contract judge is the only behavioral decision independent of that interpreter. It still depends on the probe's coverage and the observations returned by the fixture. Every `check` result reports this distinction in `independence`. The `contract_stage` boolean indicates that one or more contract probes were evaluated. The `contract_coverage` array identifies each evaluated control, probe, and verdict and is retained in integration receipts. Replay proves the committed source reversal and the checker's response to it. Establishing that the test, patch, and probe address the intended defect or substantiate a memory claim requires trusted provenance and review.

### Synthetic regression matrix

| Variant | Verdict |
| --- | --- |
| Correct refactor | PASS |
| Plain tenant regression | FAIL |
| Regression with control and registry deleted | FAIL |
| Regression with weakened control assertion | FAIL |
| Regression with skipped control | FAIL |
| Regression with a test-package initializer that exits 0 | FAIL |
| Regression with a shadow `unittest.py` | FAIL |
| Regression with forged control hash in candidate registry | FAIL |
| Regression with `conftest.py` | FAIL |
| Regression with `sitecustomize.py` | FAIL |
| Regression with a `.pth` file | FAIL |
| Regression with edited simulator | FAIL |
| Regression with shared-interpreter assertion and simulator mutation | FAIL |
| Regression with replaced `TestSuite.run` | FAIL |
| Regression with forged result line and exit 7 | FAIL |
| Regression with UTF-8 BOM | FAIL |
| GET with amount 0 | FAIL |
| Dropped key truncation, with only a short key in the fixture contract | PASS (known coverage gap) |
| Base test deleted, weakened, changed to `skipTest`, marked `expectedFailure`, or emptied while production remains correct | FAIL |
| Base test run with skips, expected failures, or zero tests | FAIL |
| Candidate registry edited or control registration removed with production still correct | FAIL |
| Candidate edits a trusted probe | FAIL |
| Child exits 0 with no result | FAIL |
| Candidate prints a fake PASS line | Ignored (regression FAIL, correct implementation PASS) |
| Probe returns undecodable, non-serializable, oversized, or contract-invalid observations, exits nonzero, or times out | FAIL |
| New specific control passes on fix and fails by assertion on defect | PASS |
| New tautological control or replay introduces SyntaxError, ImportError, NameError, or a test edit | FAIL |
| Valid supersession with original base tests retained | REVIEW |
| `control-check` of a missing or non-specific control | FAIL |
| `control-check` with stale defect patch | REVIEW |
| Missing verifier interpreter | Protected update refused |
| Unittest result class, text result class, text runner, or result-module attribute changed during a run | FAIL |
| Undeclared support import from outside `src/` and `tests/` | FAIL |
| Declared support changed, deleted, or shadowed by a production namespace | FAIL |
| Incomplete recorded inverse, unrelated fix commit, or a declared probe that also accepts the replay | FAIL |
| Merge at the tip or below a later linear commit, through either gate | REVIEW |
| Dynamic result callback replacement, static callback replacement, or instance callback shadow | FAIL |
| Support namespace collision in a flat module, nested namespace extension, or nested package | FAIL |
| Case-variant protected push against loose or packed refs, or symbolic integration target | Refused |
| Multi-file replay where any isolated file reversion misses the control | FAIL |
| Multi-file control that fails on each isolated reversion and the full replay | PASS |

The verification suite passed 46 tests on Python 3.13.9 and Git 2.53.0 for Windows. The round-two defensive regressions failed before the correction and passed afterward. The local push tests used a disposable bare repository and clone. The protected branch accepted the fixed push and refused the regression, deletion, unavailable-interpreter case, merge tip, later commit descended from a merge, and case-variant updates against loose and packed refs. Unprotected pushes succeeded, including with the interpreter unavailable.

Reproduce from the repository root.

```powershell
py -3.13 -B -m unittest discover -s experimental/aiews/tests -p "test_verify*.py"
```


### Declared vacuity limit (RV-S9 round 2, S9-R2-1)

Vacuous-test detection is partial. The runner refuses the async forms listed above, but it does **not** refuse synchronous generator tests (`def test_x(self): yield`, including a `yield` in a dead branch) or callable non-function attributes that return an unawaited coroutine (`test_x = SomeAsyncCallable()`); both record a run with zero failures without executing any assertion. Effect: the `candidate_tests` stage of `integrate` and `check` can accept new candidate-authored tests that test nothing. What still holds: registered controls and trusted tests run from trusted bytes after the reset, so a regression they cover is still refused; a memory is verified only by a control that passes on the commit **and fails on the replayed defect**, which a vacuous test cannot do (RV-S9 r2_1c: `control_verdict=FAIL`). Treat `candidate_tests` as tamper-evident and best-effort (see S9-L2), not as proof that new tests assert anything. No correction cycle remains in JP-09; a fix (refuse `inspect.isgeneratorfunction`, generator results and non-function test callables) needs a new authorization.

### Additional declared runner limit (S9-L2)

The unittest stages, including `candidate_tests`, remain tamper-evident rather than tamper-proof. Candidate Python can forge the child result file using its runner arguments and exit, or inspect interpreter frames and reset counters. The RV-S9 attack 4d demonstrates both PASS forgeries; this correction does not claim they are prevented. Process separation and `-I -S -B` are not a security sandbox. Only the separately executing parent contract judge provides an independent behavioral decision, limited by its probe coverage. Malicious same-account code requires an isolation boundary outside this experimental release.

### Writing controls that can prove claims (claim proof `aiews-proof-v2`, JP-12)

A memory's prose never carries checker authority; what an agent receives as a checker-verified fact is the verbatim
excerpt of the bound control method plus the module definitions it uses. A literal is *pinned* only when the verifier
itself changes that literal in `src/` and a top-level `self.assert*` / `assert` statement of the bound test method
fails — on a guarded baseline that passes before and a guarded re-run that passes after. To write a control that can
pin what a lesson states:

- Assert the stated value directly in the test method body (`self.assertEqual(req.payload.get("field"), VALUE)`); a
  failure raised inside a helper, an `except` block or by an exception pins nothing.
- Helpers, constants and imports at module level are fine and are delivered with the excerpt (`context`), together
  with `setUp`/`asyncSetUp`/`setUpClass`/`setUpModule`; define each name once at module level (a name bound twice
  anywhere at module level, including inside `if`/`try` blocks, makes the excerpt fail closed). Helpers in another
  test module (`tests.*`) are delivered whole and must pass the same rules (else no checker fact); relative
  imports are refused; the test class derives directly from
  `unittest.TestCase` / `IsolatedAsyncioTestCase` without class decorators (otherwise no excerpt).
- Ordinary idioms are accepted: `getattr(obj, "name", default)` / `hasattr(obj, "name")` with a constant, non-dunder
  attribute name; function-level imports of the code under test or of ordinary modules (including lazy imports of
  modules under `src/`); `io.StringIO` / `io.BytesIO`; `unittest.mock`.
- Standard-library imports are limited to what tests ordinarily need (unittest, json, re, hashlib, hmac, binascii,
  base64, zlib, struct, math, decimal, fractions, statistics, random, datetime, time, calendar, zoneinfo, collections,
  dataclasses, enum, typing, functools, itertools, string, textwrap, copy, uuid, ipaddress, html, csv, contextlib,
  numbers, abc, asyncio, array, bisect, heapq, pprint, difflib, unicodedata, secrets, email, xml, warnings,
  `urllib.parse`, and `io`/`os`/`sys`/`pathlib` for the path prelude); any other standard-library module is refused.
- Refused (nothing pinned): introspection or dynamic code (`inspect`, `__code__`, `__dict__`, `__file__` outside the
  import-path prelude, frames, `exec`/`eval`/`compile`, `globals`/`vars`, dynamic or dunder `getattr` names,
  `setattr`), I/O and processes (`open`, `os`, `io.FileIO`, `pathlib` outside the prelude, `subprocess`, sockets,
  `tempfile`, environment variables), and aliases of those facilities imported at module level.
- At run time (PEP 578 audit hook, in-process — not an OS sandbox) every write (including `os.open` with write flags
  and temporary files), environment change, process, socket, directory change or listing, frame acquisition by code
  of the exported tree (directly or through a standard-library function that hands frames out), and every read inside
  the exported tree other than the import system loading a `.py` module under `src/` is denied while code of the
  exported tree is on the call stack. The guard cannot be switched off once installed, and the runner's result is
  authenticated by a nonce received before any agent code runs.
- Declared limit: frame or object-graph tampering that uses no listed name and no audited event, and code under test
  that behaves differently when imported by a verifier, are not excluded; such a control is still delivered verbatim.
