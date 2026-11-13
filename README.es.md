# A.I.W.S.

**Guiado por personas. Potenciado por IA.**

A.I.W.S. es una metodología portable para trabajar con IA: las personas marcan el rumbo y conservan la autoridad; los agentes convierten la intención en trabajo delimitado y verificable.

[Inicio rápido](#inicio-rápido) · [Última versión estable](https://github.com/icaceresc/ai-work-system/releases/tag/v0.8.3) · [Documentación](#documentación)

[<img src="assets/flags/gb.svg" alt="" width="18" height="9"> EN](README.md) · <img src="assets/flags/py.svg" alt="" width="18" height="9"> ES · [<img src="assets/flags/de.svg" alt="" width="18" height="9"> DE](README.de.md) · [<img src="assets/flags/jp.svg" alt="" width="18" height="9"> JP](README.ja.md)

## Cómo funciona

El Human define el propósito y toma las decisiones materiales. AIWS Orchestration coordina la misión y puede delegar tareas delimitadas a Workers. Las Canonical Skills aportan conocimiento compartido, los DLC son opcionales y Worker Core con Environment Adapter orienta la ejecución. Son componentes complementarios, no fases obligatorias.

![Arquitectura de A.I.W.S.](assets/aiws-architecture.svg)

## Flujo de misión

Los roles de Orchestrator pueden combinarse en un agente, que puede trabajar directamente o delegar. El Human recibe el resultado y la evidencia para las decisiones materiales. Orca es opcional.

![Flujo de misión de A.I.W.S.](assets/mission-flow.svg)

Los diagramas están en inglés; las fuentes Mermaid editables están en el [README en inglés](README.md).

## Inicio rápido

La versión estable es **[v0.8.3](https://github.com/icaceresc/ai-work-system/releases/tag/v0.8.3)**.

1. Obtén la versión estable: `git clone --branch v0.8.3 https://github.com/icaceresc/ai-work-system.git`.
2. Abre el repositorio con un agente compatible.
3. Sigue [INSTALL.md de v0.8.3](https://github.com/icaceresc/ai-work-system/blob/v0.8.3/INSTALL.md) y verifica la instalación según sus instrucciones.

Necesitas Git, Python 3.9 o superior, acceso a este repositorio privado y un agente compatible configurado.

## Documentación

[Metodología y arquitectura](skills/ai-work-system-orchestrator/SKILL.md) · [Canonical Skills](skills/) · [Worker Core](worker/worker_core.md) · [Environment Adapter](worker/environment_adapter.example.md) · [Distribuciones](distribution/README.md) · [Evidencia y límites](project/plans/aiws-084-core-evolution.md)

**Más señal, menos ruido.** Hazlo existir. Haz que funcione. Hazlo mejor.
