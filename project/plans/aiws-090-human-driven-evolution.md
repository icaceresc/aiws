# JP-AIWS-090 — Human Driven 0.9.0: capability system

**2026-11-13 final Human decision:** JP-AIWS-090-FINAL adopts 0.9.0 as the foundation and authorizes integration, release, branch cleanup and controlled agent updates. The earlier candidate-only restrictions and NO GO statements below are historical. Comparative Behavioral and Outcome Evals remain UNKNOWN; real migration coverage remains limited. Adoption is not proof of behavioral superiority or universal reliability.

**State:** Human-approved PRODUCT TARGET, audit received, candidate implementation not yet verified. **Active candidate branch:** `feat/aiws-090-human-driven-evolution` → Draft PR #17. **Stable source:** `main` at `d9b4d6b1c9678d6ae34005d084d5124e7783ca2c`; release `v0.8.3` remains immutable. Human approves structural/naming design **on this candidate branch**, NOT merge, tag, release or plugin deployment.

## Human outcome (non-negotiable)
Make AIWS a portable, Human Driven AI work methodology usable by people with ordinary paid or free agent access, subject to actual tool/model capabilities. A newcomer should understand the architecture, install it and accomplish real bounded work. Preserve and make visible, without bloating the landing page:

- Human Driven. AI Powered.
- More Signal. Less Noise.
- Make it exist. Make it work. Make it better.
- Rigor, sin burocracia.
- Autonomía, sin irresponsabilidad.
- Excelencia, sin perfección.

**No cosmetic rename only.** The Human wants well-named, correctly routed, testable and compatible CORE and specialists. This authorizes doing the work to solve migration problems, not ignoring them because migration is hard.

## Target names and ownership (provisional exact technical design to implement and test)
- `skills/aiws-orchestration/` — new canonical identifier for current `ai-work-system-orchestrator`; displayed as **AIWS Orchestration**. Owns mission, scope, delegation, autonomy routing, Job Packets, Human gates, global verification. May coordinate or directly execute; not a mandatory agent tier.
- `worker/aiws-worker.md` — proposed canonical **AIWS Worker** instructions replacing `worker/worker_core.md`; **not a Skill**. Worker-side permissions, bounded execution, evidence, escalation. Preserve independent Human→Worker mode.
- `skills/skill-engineering/` — methodology for upgrading, evaluating, admitting, reusing and retiring skills; NOT delegation owner.
- **Data triad:** `data-engineering`, `data-analysis`, `data-science` (evolve/migrate `model-development`; cover legitimate statistical, experimental and predictive decisions without usurping descriptive analytics).
- **IT triad:** `aiws-development`, `aiws-infrastructure`, `aiws-cybersecurity` (Human addendum, 2026-11-13; supersedes the earlier unprefixed candidate names). These are portable, generic specialties, not AIWS-exclusive tools. Distinct methodologies: software implementation/review/test and maintainability; servers/operations/deployment/reliability; defensive threat modeling/access/hardening/security validation respectively. Inherit AIWS gates; do not override specialized project tooling or give blanket permission to alter systems. Migrate candidate references, discovery, packages and tests; handle any existing candidate installations safely without retaining duplicate canonical Skills.
- **Additional specialist canonicals:** `data-dictionary` (evolve `semantic-data-dictionary` preserving evidence and provenance, with progressive simple Markdown), `presentation-design`. Optional externally audited DLC stays external.
- Target **10 canonical Skills plus one portable Worker instruction layer**. These ten targets are an adopted product direction, not proof of technical completion. If a new methodology cannot meet quality/security criteria, report a concrete NO GO instead of shipping a hollow placeholder; present an actionable way to meet the Human's target.

**Compatibility is an engineering acceptance criterion, not a veto:** audit every older reference and installed path, manifests, installers, build artifacts, tests, evals, skill discoverability, routing and docs. Develop tested migration/aliases where supported. Avoid advertising duplicate active canonical IDs or silently breaking existing installations. User-facing identity may be clean even if transitional internals require a compatibility bridge. Preserve the repository and release history.

## Current audit: evidence, not scope authority
JP-AIWS-090-A completed on `main` `d9b4d6b` as A0 inspection, no behavioral campaign. Findings to retain:
- Orchestrator routing for Semantic Data Dictionary is indirect; Development and Worker Core have overlapping safeguards worth assigning to one owner each.
- Data Dictionary's canonical object pages/profiles and DEV→PUBLIC gates are rigorous but heavy for small dictionaries; support a progressive minimum.
- Data Engineering reuse case remained unresolved on one tested agent; historical synthetic runs were 2 PASS / 9 PARTIAL / 1 FAIL and 6 PASS / 5 PARTIAL / 1 FAIL; **not reliability estimates**.
- Data Analysis, Model Development and Presentation Design already contain valuable methodological boundaries, not a blank slate. No audited new IT Skill or Data Science expansion exists yet.

These observations justify test cases and specialist research. The audit recommended keeping technical IDs and deferring new IT Skills; Human has explicitly **overridden that product-scope recommendation** and authorized research, candidate implementation and migration. Risks remain valid and must be tested.

## Data Dictionary minimum and medallion
- Default lightweight product: `README.md` index + one `.md` per table/view or object. Root README may serve as the interpretive guide.
- Describe source-system objects and (when present) ingestion and transformations for Bronze → Silver → Gold with explicit lineage, object grain, ownership, update pattern and uncertainty. Source DB is *not* automatically equivalent to persisted Bronze.
- Layers and extra files only when actual layers, consumers or evidence warrant them; no obligatory lakehouse and no empty layers.
- Preserve human curation, provenance, evidence strength, unknowns, navigable relations and consumer compatibility. If DEV/PUBLIC handling is needed, use those publication gates without imposing it on all simple dictionaries.
- Use synthetic/public test fixtures only; no ExampleCo/AIE customer data or corporate paths.

## Finite execution (mission progression)
1. **Audit and contracts (A0 — received):** read JP-090-A as an input; map exact owners/overlaps, establish baseline and representative cases. Do not re-audit repetitively.
2. **Research/admission (A0/A1):** apply canonical Skill Engineering to each newly expanded domain; inspect standards, external reusable Skills and contradictory evidence. Document the smallest set of expert decisions, exclusions and testable claims. Do not make textbooks or copy unreviewed external code.
3. **CORE migration (A2 scoped):** implement `aiws-orchestration` and `aiws-worker` with correct ownership; inventory and migrate all references/installs/builders/validators, preserve runtime behavior and Human gates, implement compatibility where needed.
4. **Specialist Skills (A2 scoped):** improve audited incumbents, deliver the data and IT triads, minimal `data-dictionary`, and Presentation Design. Define specialist boundaries to avoid general-purpose duplicates. Treat all new Skills as candidate until tested.
5. **Human entry point (A1):** short multilingual README, accurate visual 3-part model and triads, visible philosophy, compatible installation and stable-release link. Explain CORE/Worker/Skills with ordinary language, not oversized diagrams or jargon.
6. **Verification and handoff:** deterministic validation, representative and held-out behavior against 0.8.3, runtime loading/discovery (report blocked as UNKNOWN), package parity, installer upgrade/rollback from 0.8.3, Windows/Linux checks, realistic safe demos and independent review. Resolve material regressions. Update Draft PR #17 with precise facts and a compact Human decision brief.

This is a **finite 0.9 candidate mission**, not a standing quality backlog. Use `project/context.md` and one active mission plan with accurate branch-local state; its `active_plan` currently references a historical mission — reconcile carefully with evidence, don't erase history. Use `scratch/` only for disposable artifacts and keep true source/evidence in the correct owner. The candidate's plan has a single writer.

## Delegation and authorization
Human authorizes planning, research, tests and bounded candidate edits on the named 0.9 branch, including material **A2 technical changes** listed in this plan and the proposed architectural/naming **A3 choices**. A Worker cannot independently approve new unlisted A3 scope or production impact. Route high-effort architectural decisions/review to capable agents; cheaper available models may implement targeted tasks, but verify actual provider/model/account and privilege. Have a different agent/Human review material author changes when available.

No changes to `main`, `v0.8.3`, stable installed plugins, repository visibility, business systems, remote infrastructure or production/customer data. No auto-merge, auto-release or live agent reinstall. Draft PR does not imply integration authorization.

## Acceptance / DONE
Deliver an auditable Draft PR with coherent new canonical IDs and worker naming, all targeted specialist methodologies genuinely authored and tested, README and language links correct, verified compatibility/upgrade path, passing relevant CI, independent technical review, explicit material limitations. Human sees the new mental model and actual differences from 0.8.3 in three minutes. **Only Human can approve merging/releasing v0.9.0.** A partial or blocked candidate is PARTIAL, never DONE.

## Candidate progress — 2026-11-13

The candidate tree implements the ten target identifiers and `worker/aiws-worker.md`, with prerelease package identity `0.9.0-alpha.2`. The Human's later IT naming addendum above is incorporated. Stable 0.8.3 remains unchanged. The candidate remains **PARTIAL / NO GO**, with delivery and material verification still outstanding; it is not a release.

Local Windows evidence reported by the integration Worker: 46 setup tests, 65 bootstrap assertions, four package builds and parity checks, specialist validators, 12 Data Dictionary mutation tests and seven IT mutation tests passed. Upgrade and rollback tests use isolated fixtures and simulated CLIs, including real 0.8.3 files from the pinned tag and synthetic managed prior-candidate trees; they do not establish real CLI upgrade or runtime discovery. Remote CI on Ubuntu 24.04 / Python 3.13.11 and Windows passed for candidate commit `0520d9486761add3e7cd60f381b3e58366b6163f`: [run 43445688674](https://github.com/icaceresc/ai-work-system/actions/runs/43445688674), including all 46 setup tests on Ubuntu. Debian WSL independently passed structural checks, builds and two migration fixtures; its full local suite was interrupted after filesystem I/O stalled. This candidate was assigned alpha.2 after different candidate contents shared alpha.1; real cache behavior remains unknown.

Independent reviews identified and prompted fixes for lost dictionary guidance, unsafe backup/rollback paths, stale evidence and an incorrectly labelled held-out case. Independent re-verification confirmed residual reporting, the six prior IDs' protection against local edits, and migration and rollback fixtures; it did not verify real CLIs. The subsequent alpha.2 version update was locally checked by its author. Backup and rollback still have documented crash, concurrent writer, cleanup and durability limitations. Textual mutation tests cover selected failures, not arbitrary semantic contradictions or agent behavior. The predeclared comparative behavioral campaign was not performed because matched isolated runtime conditions could not be verified; the prior IT and dictionary held-out cases were used or modified. See `evals/data-science/jp-090-b-independent-trials.md`, `evals/data-dictionary/jp-090-b-evidence.md` and `evals/it-triad/admission-and-evidence.md` for durable evidence and limitations.

The Human authorized candidate commit and push; `0520d9486761add3e7cd60f381b3e58366b6163f` is in Draft PR #17. The P0 evaluation design and matrix are being reviewed, with runtime isolation, stable-installation protection, independent held-out cases and actual behavioral sessions outstanding. An exploratory Codex client launch failed before creating a session due to access denial. No merge, tag, release or update of stable agents was authorized.

### JP-090-C and Triple Verification

The Human approved Engineering Tests, Behavioral Evals and Outcome Evals as complementary, proportionate dimensions. `evals/README.md` owns the brief common evidence contract; `evals/jp-090-evaluation-matrix.md` maps the dimensions to the ten Skills, Worker and cross-cutting capabilities. Independent review confirmed the definitions and corrected eight findings; this is not a behavioral or outcome PASS.

Docker Desktop was reached from PowerShell and Debian WSL. Two ephemeral, network-disabled containers received separate read-only subsets of the baseline and candidate; independently checked hashes and negative tests support isolation only for the paths and user tested. No agent runtime or authorized temporary authentication was available in the containers, and no subjects ran. Behavioral and outcome evaluations remain UNKNOWN. See `evals/jp-090-c-isolation-evidence.md` for methods and limits.

The four READMEs restore the architecture and mission-flow SVGs, local language flags and stable-release instructions. Independent visual inspection used a local GitHub-like renderer at desktop and mobile sizes, not GitHub itself; the direct Human→Worker route and mobile selector were corrected and reinspected. Actual GitHub rendering, other themes and assistive technologies remain to be checked.

**TLS continuity gate:** The Human cannot certify the WSL route that presents a public certificate chain as compliant with this computer's security policy. Do not authenticate through that route, disable TLS or the endpoint security product, install unknown certificates, or manipulate credentials. If organizationally managed, obtain the appropriate organization's authorization. A separately authorized, isolated personal environment is an alternative. Do not investigate connectivity indefinitely; continue work that does not depend on this gate. The documented attempts did not run any agent subjects; behavioral and outcome results remain UNKNOWN.

Independent review of installation documentation and the live smoke probe led to clearer migration and isolation limits and a stricter parser: text found only on stderr or in an unrecognized wrapper is not accepted as a successful response. On Windows, the final tree passed 55 setup tests and 67 bootstrap assertions with isolated fixtures and simulated CLIs; independent targeted review reproduced the corrected cases. These checks do not prove actual runtime discovery, behavior or real CLI compatibility. Remote CI must be checked on the resulting commit.

## Continuity

JP-AIWS-090-B and JP-AIWS-090-C have been executed as candidate work; their verification and outstanding limits are recorded above. Continue the authorized independent reviews and fixes that do not require the blocked authentication route. Preserve `scratch/jp090-custody/` as provisional evaluation preparation in the shared workspace; its separation from authors and subjects is not established, so it does not by itself establish an intact held-out set or completed behavioral or outcome evaluations. Future custody must be authorized and inaccessible to authors and subjects. The Human's TLS continuity gate above governs the next authentication attempt. Do not start a new mission or repeat the audit.
