# Source-to-Candidate Traceability

The adopted Instructions and protocols remain authoritative. This matrix records extraction into a portable candidate; it does not adopt, replace, or migrate any current deployment.

| Source concept | Candidate location | Treatment |
|---|---|---|
| Portable methodology; Human, Orchestrator, Worker roles; Skills versus capabilities; deployment adaptation; evidence | `SKILL.md` Trigger/workflow/routing; `references/worker-routing.md` | Preserved-compressed |
| Harness neutrality and optional integrations | `SKILL.md` and all references omit environment bindings | Preserved-compressed |
| Human UX and conversational cockpit | `SKILL.md` Trigger/DONE; `references/operating-principles.md` Human interface | Preserved-compressed |
| Proportional direct route for factual questions, simple calculations, and trivial transformations | `SKILL.md` Trigger / Always-on kernel | Kernel always-on |
| Intent maturation; desired outcome separated from proposed implementation; material ambiguity | `SKILL.md` Always-on kernel; `references/operating-principles.md` Intent and evidence | Kernel + reference detail (strengthened always-on) |
| Plan, execute, verify, finish; only one next task | `SKILL.md` workflow; `references/planning-and-continuity.md` | Preserved-compressed |
| Evidence classes and no invented material facts | `SKILL.md` workflow 3; `references/operating-principles.md` | Preserved-compressed |
| Evidence before architecture or detailed design; critical reasoning, counter-evidence, alternatives, anti-overengineering | `SKILL.md` Always-on kernel; `references/operating-principles.md` Intent and evidence / Adoption rule | Kernel + reference detail (moved from reference-only) |
| Human escalation boundaries and decision presentation | `SKILL.md` Always-on kernel / workflow 4; `references/operating-principles.md` Human gates | Kernel + reference detail (strengthened always-on) |
| Rule of adoption, YAGNI, Pareto, one owner | `references/operating-principles.md` Adoption rule | Preserved-compressed |
| Ephemeral versus persistent work | `SKILL.md` workflow 2; `references/planning-and-continuity.md` | Preserved-compressed |
| Canonical project context, active plan, reconstructive continuity | `references/planning-and-continuity.md` Project control | Preserved-compressed |
| One finite mission, admission test, no backlog, explicit closure | `SKILL.md` Always-on kernel / workflow 7 / DONE; `references/planning-and-continuity.md` | Kernel + reference detail (strengthened always-on) |
| Plan updates at phase closure and re-scope gate | `references/planning-and-continuity.md` | Preserved-compressed |
| Worker as separate execution role and non-ownership of intent or approval | `SKILL.md` workflow 5; `references/worker-routing.md` Separate roles | Preserved-compressed |
| When to delegate and when not to; no undefined build delegation | `SKILL.md` Always-on kernel; `references/worker-routing.md` Separate roles / Prepare before delegation | Kernel + reference detail (moved from reference-only) |
| Pre-delegation maturation and environment-aware bounded task | `SKILL.md` Always-on kernel / workflow 5; `references/worker-routing.md` Prepare before delegation | Kernel + reference detail (moved from reference-only) |
| Job Packet purpose, required fields, and proportional optional detail | `references/worker-routing.md` Prepare before delegation | Preserved-compressed |
| Session, model, effort, permission mode; permission distinct from autonomy | `references/worker-routing.md` Prepare before delegation | Preserved-compressed |
| Autonomy levels, stop conditions, Worker output, local technical verification | `references/worker-routing.md` Autonomy and verification | Preserved-compressed |
| Orchestrator global verification and non-self-acceptance | `SKILL.md` workflow 6; `references/worker-routing.md` | Preserved-compressed |
| Development: understand, specify, baseline, isolate, minimum implementation, proportional verification | `references/development-and-model-work.md` Repository development | Preserved-compressed |
| Repository branch discipline, dirty-tree stop, external-effect limits, gated adoption | `references/development-and-model-work.md` Repository development | Preserved-compressed |
| Proportional tests, code quality, no ceremonial artifacts, Human accountability | `references/development-and-model-work.md` Repository development | Preserved-compressed |
| Model problem, target, population, observation unit, horizon, feature availability | `references/development-and-model-work.md` Model development overlay | Preserved-compressed |
| Validation design, leakage, baseline, decision-aligned metrics, incremental experiments | `references/development-and-model-work.md` Model development overlay | Preserved-compressed |
| Guided units, methodological gates, human-first notebooks, reproducibility | `references/development-and-model-work.md` Model development overlay | Preserved-compressed |
| Semantic data dictionary domain method | Existing `semantic-data-dictionary` Skill | Excluded-owner |
| Existing semantic dictionary protocol as a direct Orchestrator reference | Separate domain Skill owner; not linked by this candidate | Excluded-intentionally |
| Product-specific Custom GPT design, preview, and deployment mechanics | Existing `gpt_design_protocol.md`, which remains authoritative for that deployment-specific work | Excluded-owner |
| Generic evaluation framework, capability registry, integration registry, or deployment configuration | No candidate artifact; no observable need established | Excluded-intentionally |
