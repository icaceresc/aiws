---
artifact_id: plan_semantic_data_dictionary_skill
artifact_version: 1
artifact_type: plan
owner: orchestrator_prime
status: completed
---

# Semantic Data Dictionary Skill Candidate

## Objetivo

Extraer del protocolo adoptado un candidate portable de `semantic-data-dictionary`, con eval cases y checks deterministas mínimos, sin adoptar ni modificar el protocolo fuente.

## Fases

1. **Hecho — extracción y diseño:** el candidate separa metodología portable de gobernanza transversal y usa tres references bajo demanda.
2. **Hecho — evals y checks:** existen cinco fixtures harness-neutral y validaciones estructurales deterministas.
3. **Hecho — verificación y cierre:** los checks pasaron, la trazabilidad fue revisada, el scope permaneció aislado y se creó el commit cohesivo.

## Gates

- El protocolo adoptado permanece intacto y sigue siendo la autoridad.
- No se introducen capabilities, MCP, contratos de deployment ni un framework genérico de evals.
- Todo contenido metodológico material del protocolo queda preservado o excluido con justificación y owner.

## Fuera de scope

- Adopción o routing del Skill.
- Cambios a `orchestrator/instructions.md`, Worker Core o arquitectura.
- Publicación, tags, merges o pushes.

## Siguiente tarea

Ninguna. Misión completada.

## Criterios de finalización

- Existe el Skill portable, sus referencias necesarias y eval cases mínimos.
- Los checks deterministas pasan, incluido `git diff --check`.
- Se conserva evidencia de trazabilidad frente al protocolo.
- La rama queda limpia tras un único commit cohesivo; `main` no cambia.
- Este plan queda `completed` y `project/context.md` vuelve a `active_plan: none`.
