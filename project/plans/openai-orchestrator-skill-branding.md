---
artifact_id: plan_openai_orchestrator_skill_branding
artifact_version: 1
artifact_type: plan
owner: orchestrator_prime
status: completed
---

# OpenAI Orchestrator Skill branding

## Objetivo

Preparar un deployment reproducible de `ai-work-system-orchestrator` para OpenAI Skills, usando el logo canónico de AI Work System y el rol conversacional Orchestrator Prime, sin modificar el Skill portable.

## Alcance

- Validar `assets/logo.png` contra las restricciones de branding de OpenAI.
- Crear el overlay versionado en `distribution/openai/`.
- Construir el paquete y ZIP deterministas mediante una allowlist explícita.

## Fuera de alcance

- Cambios a `skills/ai-work-system-orchestrator/`, sus references, evals o validators.
- Cambios a arquitectura, protocolos, Worker Core, manifest portable, publicación, merge o push.

## Verificación requerida

- Ambos validators existentes y el builder portable pasan.
- El builder OpenAI valida el PNG, el YAML y la allowlist.
- Dos ZIP consecutivos tienen el mismo SHA-256; el logo empaquetado coincide byte a byte con el canónico.
- Inspección exacta del ZIP y `git diff --check` pasan.

## DONE

- El overlay queda fuera del Skill portable, con `Orchestrator Prime` como display name.
- El ZIP uploadable reproducible contiene solamente los archivos autorizados.
- La misión queda `completed` y `project/context.md` vuelve a declarar `active_plan: none`.
