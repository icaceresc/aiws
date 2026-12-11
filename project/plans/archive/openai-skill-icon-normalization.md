---
artifact_id: plan_openai_skill_icon_normalization
artifact_version: 1
artifact_type: plan
owner: orchestrator_prime
status: completed
---

# OpenAI Skill icon normalization

## Objetivo

Hacer que el build del deployment OpenAI incluya `assets/icon.png` e `assets/icon.svg` derivados determinísticamente de `assets/logo.png`, para preservar el branding canónico si ChatGPT normaliza el metadata hacia SVG.

## Evidencia

- El ZIP previo importó `assets/icon.png` correctamente, con el logo canónico intacto.
- ChatGPT generó un `assets/icon.svg` azul genérico y reescribió ambos iconos del metadata hacia ese archivo.
- PNG y SVG están soportados; el cambio es una normalización específica del deployment OpenAI, no un cambio del asset canónico.

## Alcance

- Modificar el builder OpenAI y su overlay versionado.
- Generar un SVG UTF-8 autocontenido con el PNG canónico embebido como data URI.
- Validar integridad PNG/SVG, allowlist del ZIP y determinismo de dos builds.

## Fuera de alcance

- Cambios al Skill portable, `skills/**`, evals, protocolos, Architecture, Worker Core o arquitectura del plugin genérico.
- Añadir el policy o metadata runtime generados por ChatGPT.
- Merge, push o publicación.

## Verificación requerida

- Ambos validators existentes, build genérico, `py_compile` y `git diff --check` pasan.
- El PNG canónico y `assets/icon.png` son byte a byte idénticos.
- El SVG tiene el canvas requerido, contiene exclusivamente el PNG embebido y no tiene scripts ni referencias externas.
- La allowlist exacta del ZIP contiene `SKILL.md`, `references/*`, `agents/openai.yaml`, `assets/icon.png` y `assets/icon.svg`.
- Dos ZIP consecutivos tienen el mismo SHA-256.

## DONE

- Commit local `fix: preserve Orchestrator branding through OpenAI normalization` creado tras verificaciones exitosas.
- La misión queda `completed` y `project/context.md` vuelve a declarar `active_plan: none`.

## Resultado

- Dos builds consecutivos produjeron el mismo ZIP: `ec08a960db5497b08bda3a8bcf1737922e826acd4883566578b76158687effc4`.
- `assets/logo.png` e `assets/icon.png` comparten SHA-256 `12e1b9a7f978c8f1a06cff092392bc4f62cb9268ef04bd0148f313baffe18e71`.
- El SVG derivado tiene SHA-256 `754334616e00931f8fdcf89653eb615169c30855233c148a5a40cd9815d501f1`.
