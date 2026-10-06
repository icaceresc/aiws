# Master Mold lineage

**NON-AUTHORITATIVE — HISTORICAL LINEAGE ONLY.** Curated from the original Git repository (read-only) and a prior archaeology pass. No source text is reproduced; the private raw archive remains the faithful record.

Labels: **FACT** — verified in the original repository. **INFERENCE** — reasoned from facts. **HUMAN RECOLLECTION** — stated by the Human, not documented in the repository. Conceptual similarity to AIWS is never claimed as documented causality.

## 1. Origin problem

- **HUMAN RECOLLECTION.** The idea began in a conversation with a chat assistant. The motivating intuition: current AI systems have weak persistence and low-determinism behavior; a "Master Mold" could preserve learning and produce specialized Sentinels that inherit it.
- **FACT.** The repository's roadmap describes a pre-open-source phase (V1, January–June 2026) as a private, monolithic workflow notebook. That phase is not present in the repository's Git history, which begins on 2026-07-06 with "Master Mold V2" and holds about 30 commits across roughly two weeks.
- **FACT.** The name and vocabulary (Master Mold, Sentinel, Pilot) were deliberately borrowed from fiction as teaching analogies. "Sentinel" is the English rendering of the repository's Spanish *Centinela*.

## 2. Master Mold model

**FACT.** V4, the most elaborate documented form, separated three layers: a universal core prompt (the "laws"), a private, Git-ignored deployment layer for environment-specific context, and a per-project hidden folder holding the mission state. Reusable roles and blueprints lived in the public layer. A set of engineering principles (YAGNI, KISS, DRY, SSOT, SoC/SRP and a "predictable once execution" rule) was declared mandatory for every Sentinel. A public/private split was enforced by convention and `.gitignore`, not by tooling.

## 3. Sentinel lifecycle

**FACT.** The glossary defines a Sentinel as a temporary AI session invoked for a specific task that combines the core with a blueprint; the README says it wakes, executes and disappears. At start-up it assembled itself from blueprints and skills, the project's mission file, and persistent memory. Delegation to sub-roles used a task-contract template with a fixed output format. A "critic loop" had a QA role annotate a draft file before completion. Destructive or sensitive actions required the Human to write a justification in an approval file before the agent resumed.

**INFERENCE.** There was no per-Sentinel identity or generational lineage. "V2…V5" are versions of the protocol, not of Sentinels. Improvement accrued to the files.

## 4. Persistence and learning

**FACT.** A Librarian role routed knowledge to the Sentinel and decided where a lesson belonged, across three levels: the current project's mission file; the private deployment layer, or a specific blueprint; and the universal core. Level 3 changes required a Human-approved proposal. The Librarian was told to discard trivial lessons.

**FACT.** Atomic checkpoints (commit or snapshot before risky edits) were mandated for resilience against context collapse.

## 5. Implemented versus aspirational

| Capability | Status | Basis |
|---|---|---|
| Role, contract and memory conventions as Markdown | Implemented | **FACT** |
| Three-level learning routing | Described as a rule an LLM follows | **FACT** (no mechanism enforcing it) |
| Human approval for universal changes | Described as a rule | **FACT** |
| Deterministic hooks | Aspirational | **FACT** — the hooks file, once introduced, stayed empty in every version |
| Machine-checkable contracts | JSON schemas drafted in the V5 MVP, removed at the native-plugin migration; no validator | **FACT** |
| Automated tests or evaluation of behavior change | Absent | **FACT** — no test or eval artifact in any reachable commit; the only script is a one-off documentation converter |
| Installation and public/private sync | Manual | **FACT** |
| "Project that manages projects" (V6 "Inception") | Roadmap statement only | **FACT** |

## 6. Failure and fragility modes

- **Probabilistic enforcement (INFERENCE from FACT).** Rules, memory reads and skill use depended on the model choosing to comply. The repository's own audit classified rules as deterministic only by context injection (high fidelity, not guaranteed), and memory reads and automatic skill use as probabilistic.
- **No evidence discipline (FACT).** No stable baseline, regression set or evaluation existed to show that a change helped.
- **Layer blurring and manual sync (FACT).** Public framework, private deployment and project memory were separate by convention; copying files into each tool's configuration was a manual step.
- **Platform churn (FACT).** Within about two weeks the design was restructured several times: a V5 reorganization, a short-lived installer-based plugin variant that survives only as an unreferenced commit, a native-plugin migration, and a factory pattern created because the target CLI loaded statically defined agents read-only.
- **Source hygiene (FACT).** Earlier versions needed purging of hard-coded organization data and absolute local paths, which is why this lineage summarizes rather than copies.

## 7. Master Mold → AIWS conceptual mapping

Each row is **INFERENCE**: a shared problem and a current mechanism, not documented inheritance.

| Master Mold idea | Problem addressed | Current AIWS mechanism |
|---|---|---|
| Persistent files and per-project mission file | Loss of session context | Git-tracked `project/context.md` and finite plans; state is reconstructed from files, not chat |
| Task-contract template | Agent ambiguity in delegation | Bounded Job Packets with explicit autonomy levels and stop conditions |
| Roles, blueprints, skills | Specialization | Domain Skills plus Worker setup and Worker Core |
| QA critic loop | Self-error | Independent verification; a Worker never approves its own work globally |
| Human-justified approval file | Unsafe autonomous action | Human gates and autonomy levels (A0–A3) |
| Librarian and three-level learning | Reusable learning | Evidence-backed candidate → real use → adoption or rollback through a gate, with one owner per concern |
| Atomic checkpoints | Lost progress | Feature branches and Git baselines |
| Deterministic/probabilistic classification | Unreliable instruction-following | Deterministic validators and evals under `evals/` |

## 8. What AIWS deliberately does differently

- **Evidence before permanence.** A lesson becomes a permanent rule only when it solves an observed problem the current system does not solve, with the smallest sufficient change.
- **One owner per concern.** Not every local lesson becomes core knowledge; project state, environment bindings and stable method live in different owners.
- **No self-acceptance.** An agent may propose a change to its own instructions; it does not adopt it. Adoption passes through a Human or Orchestrator gate.
- **Verification is executable where possible.** Validators and evals replace trust in prose.
- **No Sentinel type.** Specialization comes from domain Skills; Master Mold's runtime, prompts and agent concept are not ported.
