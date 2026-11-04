# AI Work System — Architectural North Star

AI Work System define una metodología portable para convertir intención humana en trabajo técnico verificable. Este documento describe su dirección arquitectónica; no sustituye los protocolos operativos ni afirma que todas sus primitivas futuras ya estén implementadas.

```text
                    AI WORK SYSTEM

                    ┌───────────┐
                    │   Human   │
                    └─────┬─────┘
                          │
                  responsibility
                          │
                    ┌─────▼─────┐
                    │Orchestrator│
                    └─────┬─────┘
                          │
              ┌───────────┴───────────┐
              │                       │
          Skills                  Capabilities
      "how to work"             "what I can do"
              │                       │
              │                 Deployment Adapter
              │                       │
              │              ┌────────┴────────┐
              │              │                 │
              │           Native             MCP
              │           tools             servers
              │
              └────────── Worker(s)
                           │
                           ▼
                       Evidence
                           │
                           ▼
                       Auto Evals
                           │
                     PASS / Gate
```

Los harnesses y runtimes son intercambiables: Codex / Claude / ChatGPT / LangGraph-based systems / future runtimes.

## Principios

- **Human responsibility.** El humano conserva responsabilidad, criterio y decisiones materiales.
- **Orchestrator.** Traduce intención en trabajo delimitado, coordina, verifica y escala los gates humanos.
- **Skills.** Representan workflows portables: “cómo trabajar”.
- **Capabilities.** Representan capacidades lógicas: “qué puede hacerse”.
- **Deployment Adapter.** Adapta el CORE agnóstico al entorno real. Un deployment puede poseer sus runtimes, secrets, tools, resources, permisos y bindings concretos.
- **Native / MCP.** Una capability puede exponerse mediante herramientas nativas u otros bindings. MCP es un binding/protocolo candidato importante, no una dependencia obligatoria del CORE.
- **Workers.** Ejecutan trabajo técnico delimitado; no redefinen por sí mismos intención, arquitectura ni metodología.
- **Evidence.** El trabajo debe producir evidencia verificable.
- **Auto Evals.** La dirección es automatizar verificaciones y evaluaciones donde sea razonable, escalando al humano solo las decisiones que requieren criterio.
- **Harness neutrality.** AI Work System no depende de Codex, Claude, ChatGPT, LangGraph ni de otro runtime particular.

Un deployment puede asignar responsabilidades estratégicas y de ejecución a distintos Orchestrators: el estratégico madura la misión y protege los gates humanos; el ejecutor coordina trabajo técnico autorizado, puede ejecutar una unidad acotada y consolida evidencia. Son responsabilidades existentes, no capas obligatorias ni nuevos owners. El ejecutor no amplía el alcance ni autoriza por iniciativa propia arquitectura, ownership o integración; sus cambios materiales requieren revisión técnica independiente. El contrato operativo permanece en [Worker routing](skills/ai-work-system-orchestrator/references/worker-routing.md) y [Development work](skills/ai-work-system-orchestrator/references/development-and-model-work.md).

## CORE y deployments

El CORE define reglas y contratos portables. Cada deployment conecta las capabilities y resources propias de su entorno; sus detalles concretos —incluidos sistemas, secretos, permisos y bindings— no pertenecen al CORE. Orca, GitHub, GitLab y Jira son opciones de deployment, no dependencias obligatorias. Por ello, una implementación de deployment puede variar sin modificar la metodología central. La analogía de un hub USB describe solo esta separación: el CORE mantiene el contrato y cada deployment conecta lo que le corresponde.

## Estado actual y North Star

**Implemented today:** roles Human/Orchestrator/Worker, the canonical portable Orchestrator Skill for general behavior, the canonical CRISP-DM Model Development Skill, the canonical Semantic Data Dictionary Skill, the canonical Presentation Design Skill, the canonical Data Analysis Skill, Worker Core, per-repository project control, deployment adapter pattern, and evidence-based work.

**North Star / evolving primitives:** additional specialized Skills, logical capabilities/resources, automated evals, and MCP bindings.

The 0.8.0 candidate builds OpenAI (ChatGPT/Codex) and native Claude Code plugins, plus project-local Antigravity and OpenCode Skill distributions. All derive the five canonical Skills from `skills/`; packaging does not create a second methodology owner. Worker Core deployments are separate. The [distribution guide](distribution/README.md) and [mission plan](project/plans/aiws-080-product-foundation.md) distinguish package validation from observed loading. This North Star does not claim that a formal capability registry, MCP server, or generic eval framework already exists; the optional Windows workstation bootstrap is implemented separately.
