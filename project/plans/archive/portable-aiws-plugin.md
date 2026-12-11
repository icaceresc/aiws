---
artifact_id: plan_portable_aiws_plugin
artifact_version: 1
artifact_type: plan
owner: orchestrator_prime
status: completed
---

# Portable AI Work System plugin candidate

## Objetivo

Preparar un candidate portable, skills-only, de AI Work System: un Skill de Orchestrator, sus fixtures y validator, una distribución Agent Plugin y un builder determinista. El deployment Custom GPT y sus owners permanecen sin adopción ni modificación.

## Fases

1. **Extracción y diseño** — hecho. Se separó CORE portable, material de deployment y owners de dominio con trazabilidad explícita.
2. **Implementación acotada** — hecho. Se crearon el Skill candidate, fixtures, validator, manifest, README y builder allowlist.
3. **Verificación y cierre** — hecho. Validators, build determinista, inspección allowlist, parse del manifest y revisión de diff pasaron.

## Gates

- El baseline debe ser exactamente el candidate validado `1778d04` antes de cambiar archivos versionados.
- Ningún material de deployment o legacy entra silenciosamente al CORE portable; toda exclusión debe quedar trazada.
- La verificación debe pasar antes de commit y cierre.

## Fuera de alcance

- Adopción o migración del Custom GPT vigente.
- Cambios a arquitectura, protocolos adoptados, Worker Core o routing vigente.
- MCP, capability registry, Worker Skill, deployment privado, publicación, tag, merge o push.

## Siguiente tarea

Ninguna; misión terminada.

## DONE

- Existen el Orchestrator Skill candidate portable, trazabilidad, al menos cinco fixtures positivos y tres negativos, y validator determinista.
- Existe manifest portable skills-only, README de distribución y builder allowlist; `dist/ai-work-system/` fue generado y verificado.
- No hay dependencia MCP ni cambio al deployment vigente.
- La rama contiene un commit `feat: add portable AIWS plugin candidate`, está limpia, el plan está `completed` y `project/context.md` declara `active_plan: none`.
