---
artifact_id: plan_orchestrator_always_on_kernel
artifact_version: 1
artifact_type: plan
owner: orchestrator_prime
status: completed
---

# Strengthen portable Orchestrator always-on kernel

## Objetivo

Hacer explícitos en el cuerpo principal del Skill portable los invariantes metodológicos críticos, manteniendo el detalle en references, y reconstruir los ZIPs standalone y OpenAI desde ese mismo source.

## Fases

1. **Baseline y fuentes** — hecho. Baseline limpio confirmado; arquitectura, protocolos, Skill, references, evals y trazabilidad inspeccionados.
2. **Kernel y trazabilidad** — hecho. El kernel compacto quedó explícito y la matriz registra cada promoción a always-on sin mover el detalle de las references.
3. **Build y verificación** — hecho. Builders allowlist, validators, inspección de paquetes, reproducibilidad de ZIPs, `py_compile` y `git diff --check` pasaron.
4. **Cierre** — hecho. El estado persistente vuelve a no tener plan activo; el commit local deja el baseline limpio.

## Gates

- Los protocolos adoptados y la arquitectura no se modifican.
- El Caso 1 conserva su oracle; el kernel corrige la clase de error sin fijar ejemplos de deployment.
- No se introduce arquitectura, routing, Skills de dominio ni dependencias fuera de alcance.
- El commit local solo ocurre tras pasar todas las verificaciones requeridas.

## Fuera de alcance

- MCP, capability registry, Deployment Adapter general, router, Worker Skill, semantic-data-dictionary adoption y nuevos domain Skills.
- Cambios de arquitectura, protocolos fuente, merge, push, tag, release o publicación.

## Siguiente tarea

Ninguna; misión terminada.

## DONE

- Los invariantes críticos están explícitos en `skills/ai-work-system-orchestrator/SKILL.md`, sin duplicar el detalle de sus references ni introducir dependencias de harness.
- La trazabilidad registra el traslado de placement; los evals y protocolos fuente permanecen válidos y sin cambios no autorizados.
- Existen ZIPs deterministas para la Skill standalone y el Plugin OpenAI, con allowlists verificadas y SHA-256 idénticos en builds consecutivos.
- Validators, builds, `py_compile` y `git diff --check` pasan; el commit local es `fix: strengthen portable orchestrator kernel`; este plan queda `completed` y el contexto declara `active_plan: none`.

## Resultado

- El standalone `dist/standalone/ai-work-system-orchestrator.zip` contiene únicamente el Skill y sus cuatro references allowlisted; SHA-256 `294548baf676b11617479d93eac229a31bbfdc6253f06dff255b445ee5c5bd2e` en dos builds consecutivos.
- El Plugin `dist/openai/ai-work-system.zip` se reconstruyó desde el mismo source; SHA-256 `dc311a34c751d1ea1af5da4ca936498e30339ba662ccb30819bd869812cce786` en dos builds consecutivos.
