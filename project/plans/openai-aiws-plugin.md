---
artifact_id: plan_openai_aiws_plugin
artifact_version: 1
artifact_type: plan
owner: orchestrator_prime
status: completed
---

# OpenAI AI Work System Plugin

## Objetivo

Construir el primer deployment OpenAI skills-only de AI Work System como Plugin uploadable, con el Skill portable `ai-work-system-orchestrator` como unico contenido conductual.

## Alcance

- Crear `tools/build_openai_plugin.py` con una allowlist positiva.
- Producir `dist/openai/ai-work-system/` y `dist/openai/ai-work-system.zip`.
- Derivar el manifest desde `distribution/agent-plugin/plugin.json` y anadir solo la presentacion OpenAI autorizada.
- Copiar `assets/logo.png` byte a byte y validar sus restricciones PNG existentes.
- Empaquetar solamente el Orchestrator Skill y sus references.

## Fuera de alcance

- Cambiar fuentes portables, arquitectura, protocolos, Worker Core o el Orchestrator Skill.
- Incluir MCP, apps, hooks, tools, capabilities, default prompt, Worker Skill o `semantic-data-dictionary`.
- Plugin Creator, adopcion o migracion legacy, merge, push, tag o publicacion.

## Verificacion requerida

- Ambos validators existentes, el build generico y el build OpenAI pasan.
- El manifest, layout, allowlist, PNG, SHA del logo y root del ZIP se verifican internamente.
- Dos builds consecutivos producen el mismo SHA-256 del ZIP.
- `py_compile`, `git diff --check` y la comprobacion de fuentes portables sin cambios pasan.

## DONE

- Existe un ZIP reproducible y directamente uploadable como `AI Work System` con el Orchestrator Skill unicamente.
- Se crea el commit local `feat: add OpenAI AI Work System plugin deployment` tras verificacion exitosa.
- El plan queda `completed` y `project/context.md` vuelve a `active_plan: none`.

## Resultado

- `tools/build_openai_plugin.py` produce un Plugin portable OpenAI con el Orchestrator Skill unicamente.
- El ZIP reproducible resultante tiene SHA-256 `2768b006b903af2896015904b9e5e273c6af03a9d5f21a53af456c6472e6e472`.
- Los dos validators existentes, el build generico, el build OpenAI y `py_compile` pasaron.
