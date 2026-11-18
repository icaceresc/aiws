# A.I.W.S. 0.9.201 — Project Persistence

**Human Driven. AI Powered.**

Las personas deciden el rumbo y conservan la autoridad. Los agentes convierten ideas en trabajo acotado con evidencia. AIWS aporta un método compartido para alcance, autorizaciones, verificación y continuidad, reduciendo la necesidad de reconstruir decisiones en cada sesión. No garantiza resultados correctos.

[English](README.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [日本語](README.ja.md)

## Dos fundamentos canónicos, cuatro capacidades esenciales

1. **AIWS Orchestration** define la misión, coordina el trabajo y verifica el resultado contra el objetivo.
2. **AIWS Worker Core** guía la ejecución acotada: inspeccionar, implementar, comprobar y reportar evidencia dentro de la autorización.
3. **Intelligent Routing** elige ejecución directa o Workers, agentes, modelos y esfuerzos según la tarea, las opciones disponibles y los recursos. Distingue configuración solicitada de configuración observada.
4. **Project & Scratch / Persistence** conserva objetivos, decisiones y avances entre sesiones en `project/`; los experimentos descartables van en `scratch/`, ignorado por Git. Git preserva cambios revisables. Desde 0.9.201, hooks de solo lectura en Claude Code, Codex, Antigravity y OpenCode entregan a cada sesión nueva el plan activo y advierten cuando `project/` es inconsistente; solo el escritor de la misión lo modifica.

Orchestration y Worker Core son los dos fundamentos. Routing y Persistence permiten aplicarlos entre tareas y sesiones. Las Skills especializadas aportan métodos técnicos cuando hacen falta, sin crear otra capa de coordinación.

```mermaid
flowchart LR
    H[Human] --> O[AIWS Orchestration]
    O --> W[Workers]
    W --> V[Verified results]
    V --> H
    R[Intelligent Routing] -.-> O
    P[Project Persistence] -.-> O
    P -.-> W
    S[Specialist Skills] -.-> W
```


El Human autoriza el alcance y acepta el resultado. Un Orchestrator puede ejecutar directamente o delegar un **Job Packet**: contrato acotado con objetivo, contexto, cambios permitidos, autoridad, criterios de aceptación y reporte.

## Agentes y Orca

Codex, Claude Code, Antigravity y OpenCode pueden coordinar o ejecutar mediante sus mecanismos nativos de instrucciones y Skills. Orca es un runtime opcional para espacios de trabajo, Workers gestionados y evidencia; no es un quinto agente ni un requisito. ChatGPT puede preparar misiones mediante el Plugin AIWS existente; su actualización efectiva se verifica dentro de ChatGPT.

## Instalar y comenzar

Se necesitan Git, Python 3.9+ y un agente compatible configurado. Este repositorio requiere actualmente acceso privado. Partí de [v0.9.201](https://github.com/icaceresc/ai-work-system/releases/tag/v0.9.201):

```text
git clone --branch v0.9.201 https://github.com/icaceresc/ai-work-system.git
cd ai-work-system
python -B deployment/setup/aiws_setup.py plan
```


Pedile a tu agente instalar o actualizar AIWS siguiendo [INSTALL.md](INSTALL.md), revisar el plan detectado, aplicarlo y verificar con sesiones nuevas. Clonar no instala AIWS. Para trabajar, describí el objetivo y sus límites; usá un Job Packet cuando delegar aporte valor. La actualización conserva autenticaciones y configuración nativas; el instalador ofrece respaldos y rollback.

## Limitaciones conocidas

0.9.2 conserva el **FAIL** integral de la prueba de fuego histórica. Adopta las correcciones autorizadas posteriores sin repetir esa prueba. Routing es heurístico y depende del contexto; no es un optimizador matemáticamente demostrado. No se midieron mejoras de fiabilidad ni ahorros de cuota o dinero. El detector de trazas tiene falsos positivos y negativos: requiere revisión semántica; su silencio no demuestra seguridad.

[FAIL histórico](evals/four-pillars/jp092-fire-evidence/REPORT.md) · [Hallazgos del detector](evals/four-pillars/jp092-corrective/review-2.md) · [Release y rollback](distribution/RELEASE-0.9.201.md)

## Fuentes

[Orchestration](skills/aiws-orchestration/SKILL.md) · [Worker Core](worker/aiws-worker.md) · [Skills](skills/) · [Distribuciones](distribution/README.md) · [Licencia MIT](LICENSE)

**Make it exist. Make it work. Make it better.**
