---
artifact_id: plan_orchestrator_skill_pre_eval_revision
artifact_version: 1
artifact_type: plan
owner: orchestrator_prime
status: completed
---

# Orchestrator Skill pre-eval revision

## Objetivo

Aplicar exclusivamente las correcciones adoptadas de la auditoría independiente al candidate portable del Orchestrator antes de su behavioral eval.

## Alcance autorizado

1. Dar al fixture `worker-result-requires-independent-verification` objetivo, scope, criterios DONE y evidencia del Worker que permitan una verificación independiente real.
2. Restaurar en `worker-routing.md` la heurística portable que prioriza effort sobre cambio de modelo cuando el modelo ya es adecuado.

## Fuera de alcance

- Cambios a `SKILL.md`, manifest, builder, Architecture, protocolos fuente, Worker Core, semantic-data-dictionary, MCP/capabilities, adopción, publicación, merge o push.
- Soporte o cobertura evaluativa para Worker en el mismo proceso que el Orchestrator.

## Verificación

- Validators de Orchestrator y semantic-data-dictionary; build y verificación del package; `git diff --check`.
- Los protocolos fuente permanecen idénticos a `main`.
- Revisión manual del ground truth del fixture y de la ausencia de cambios de comportamiento no autorizados.

## Resultado

- El fixture permite contrastar reporte, scope, checks y criterios DONE sin revelar la respuesta al grader.
- La selección portable de effort frente a modelo quedó preservada sin nombres de vendors.
- Plan cerrado; `project/context.md` mantiene `active_plan: none`.
