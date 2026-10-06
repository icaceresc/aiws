# Master Mold

**NON-AUTHORITATIVE — HISTORICAL LINEAGE ONLY**

<p align="center">
  <img src="assets/master-mold-lineage.png"
       alt="Pixel-art homage showing the conceptual lineage from Master Mold to AI Work System"
       width="100%">
</p>

<p align="center"><em>From a dream of persistent AI agents to a practical system for reliable AI work.</em><br>
Original AIWS artwork: a historical and emotional tribute, not an architecture diagram.</p>

This directory preserves, in curated form, the history of **Master Mold**: an earlier attempt to give AI agents persistent, reusable learning. It is the conceptual spark that eventually led to AI Work System (AIWS). It does not define, constrain or supply any current AIWS behavior. The authoritative system is `skills/`, `worker/worker_core.md` and `project/`.

The faithful, unedited record lives in a private raw archive outside this repository. What follows is an interpretation, not a copy.

```mermaid
flowchart LR
    G["Gemini chat<br/>(human recollection)"] --> MM["Master Mold<br/>V2–V5, Jul 2026"]
    MM --> F["Real-world friction<br/>and lessons"]
    F --> A["AI Work System"]
```

## The problem it tried to solve

Two weaknesses of working with AI agents motivated it:

- **Weak persistence.** Each session starts from nothing; what was learned yesterday is gone.
- **Low determinism.** The same instructions can produce different behavior from one run to the next.

The question was: could a "Master Mold" preserve what previous work had discovered, and use it to assemble specialized **Sentinels** that start from that accumulated knowledge instead of from zero?

## What a Sentinel actually was

A Sentinel was **not a numbered generation that replaced the previous one**. It was a short-lived task agent, assembled at invocation time from persistent files: the universal rules, a role or blueprint, the mission state of the current project, and written memory. When the task ended, the agent disappeared. What improved over time was the persistent mold — the files — not any individual Sentinel.

```mermaid
flowchart LR
    M["Persistent mold<br/>rules · blueprints · memory"] --> S1["Ephemeral Sentinel<br/>(one task)"]
    S1 --> L["Lessons written<br/>back to files"]
    L --> M
    M --> S2["Next Sentinel"]
```

## What was implemented, and what was not

**Implemented** — as Markdown instructions that an LLM was expected to read and follow:
universal rules, role blueprints (including a QA critic and a Librarian), a task-contract template for delegation, a three-level learning scheme, per-project mission files, and a rule requiring Human approval for universal changes. In its last form it became a plugin of rules and skills for a vendor CLI.

**Aspirational** — described but never backed by working machinery: deterministic hooks (the hooks file stayed empty), automated validation of the contracts, reproducible evaluation of whether a change improved behavior, and the later "system that builds systems" vision.

## Why it proved fragile

Almost every guarantee depended on a model voluntarily reading and obeying prose. Nothing verified that it did. Synchronizing the repository with each tool's configuration was manual, and the repository blurred public framework, private deployment and project memory. Master Mold's own later work recognized the problem: it classified its mechanisms as deterministic, semi-deterministic or probabilistic, and moved toward a plugin to stop relying on the model choosing to read its instructions.

## What survived in AIWS

Ideas, not architecture. Persistent state, bounded task contracts, specialization, independent review and curated learning all reappear in AIWS, each rebuilt on stronger mechanisms: Git-tracked project control, Job Packets with autonomy levels, domain Skills, independent verification, and an adoption rule that requires evidence before anything becomes permanent. See [lineage.md](lineage.md) for the mapping and for what is evidence versus interpretation.

## Why AIWS does not inherit it

AIWS keeps the question and discards the answer. It does not port Master Mold's runtime, prompts or "Sentinel" concept. Learning enters the system only through evidence, a single owner and a Human or Orchestrator gate; it never accumulates automatically. Where this directory and the current system differ, the current system governs.
