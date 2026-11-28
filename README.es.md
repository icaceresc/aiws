<p align="center">
  <a href="README.md"><img src="docs/flags/gb.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.md">English</a> &nbsp;·&nbsp;
  <a href="README.es.md"><img src="docs/flags/py.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.es.md"><b>Español</b></a> &nbsp;·&nbsp;
  <a href="README.de.md"><img src="docs/flags/de.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.de.md">Deutsch</a> &nbsp;·&nbsp;
  <a href="README.ja.md"><img src="docs/flags/jp.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ja.md">日本語</a> &nbsp;·&nbsp;
  <a href="README.zh.md"><img src="docs/flags/cn.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.zh.md">中文</a> &nbsp;·&nbsp;
  <a href="README.ru.md"><img src="docs/flags/ru.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/hero-dark.svg">
    <img src="docs/hero-light.svg" alt="AIE-WS 0.9.500, el AIE Work System: Human Driven, AI Powered, Evidence Verified. Un panel de control con siete luces testigo encendidas." width="100%">
  </picture>
</p>

<p align="center">
  <img alt="Versión 0.9.500" src="https://img.shields.io/badge/version-0.9.500-AC009B?style=flat-square">
  <img alt="Agentes: Claude Code, Codex, Antigravity" src="https://img.shields.io/badge/agents-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Antigravity-6B4A78?style=flat-square">
  <img alt="Casa: Orca" src="https://img.shields.io/badge/home-Orca-CF02C0?style=flat-square">
  <img alt="Probado en Windows 11" src="https://img.shields.io/badge/tested-Windows%2011-0078D4?style=flat-square">
  <img alt="Licencia MIT" src="https://img.shields.io/badge/license-MIT-lightgrey?style=flat-square">
</p>

# AIE-WS — The AIE Work System

## El problema que resuelve

Los agentes de IA escriben código rápido, pero dicen "listo" sin pruebas, se salen del alcance y olvidan todo entre sesiones.
AIE-WS te hace CEO de un equipo de ingeniería de IA: cada misión tiene un contrato escrito y cada resultado vuelve con evidencia.
Sus controles funcionan como alarmas con luz testigo: no solo existen, te muestran que están encendidos.

AIE-WS no es una aplicación nueva. Se instala en los agentes que ya usás: Claude Code, Codex y Antigravity. Agrega
instrucciones, Skills y unos pocos hooks pequeños. En los comandos se escribe `aiews`. Es el primer producto de AIE (AIE =
Analytics, Intelligence and Engineering).

## Tu equipo de ingeniería de IA

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/hierarchy-dark.svg">
    <img src="docs/hierarchy-light.svg" alt="Cuatro niveles: Human (CEO), Head of Engineering (perfil Strategic Companion, tu alias en Orca), un Project Orchestrator por misión y Workers en Claude Code, Codex o Antigravity. El Job Packet y el GO bajan; la evidencia y los informes suben." width="720">
  </picture>
</p>

| Rol | Hace | Nunca |
|---|---|---|
| 👤 **Human** | El CEO. Fija el objetivo, da el GO, acepta el resultado. | — |
| 🧭 **Head of Engineering** | Tu bot principal en Orca, la casa oficial de AIE-WS. Desarrolla la idea con vos, escribe el **Job Packet**, inicia un Orchestrator después de tu GO y revisa sus informes contra la evidencia. | Ejecutar el trabajo. |
| 🗺️ **Project Orchestrator** | Uno por misión. Escribe el plan, elige cada Worker con **Smart Routing**, verifica la evidencia. | Ampliar el alcance. |
| 🛠️ **Workers** | Hacen una tarea acotada, la verifican localmente, informan con evidencia. | Aceptar su propio trabajo. |

- **Head of Engineering** es un rol, no un programa. Elegís un bot de Orca para ese rol (`install --orca-bot <name>`). El
  bot conserva el nombre que le diste, por ejemplo Punky. AIE-WS instala el rol como su perfil *Strategic Companion*.
- **Job Packet**: el contrato de la misión: objetivo, alcance, qué puede y qué no puede cambiar, verificaciones, condiciones
  para parar y las decisiones que siguen siendo tuyas ([plantilla](deployment/orca/companion/job-packet-template.md)).
- **Smart Routing**: una tabla mantenida que sugiere agente, modelo y esfuerzo para cada tipo de tarea, y siempre pone una
  revisión independiente en otra familia de agentes ([tabla](deployment/orca/smart-routing.md)). Una heurística, no un óptimo medido.
- **Tres agentes**: Claude Code, Codex y Antigravity. OpenCode se quitó en 0.9.400; `plan` lista sus restos como limpieza opcional y no cambia nada.

## Alarmas con luz testigo: sensores que demuestran que funcionan

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/controls-dark.svg">
    <img src="docs/controls-light.svg" alt="Un panel de control con siete tarjetas encendidas: guard, Evidence Loop, chequeo de informes, medidor de tokens, continuidad y memoria, registro de eventos v1 y conjunto de regresión, cada una con la prueba de que corre." width="100%">
  </picture>
</p>

Cada control no solo existe. Te muestra que está encendido.

| | Control | Qué hace | Luz testigo: cómo ves que está encendido |
|---|---|---|---|
| 🛡️ | **Guard** | Antes de que corra un comando de shell, deniega listar el entorno, desactivar un sandbox, saltear los hooks de Git o matar procesos por nombre. | `aiews-guard-canary` recibe respuesta solo cuando el guard está corriendo. Visto en vivo en los tres agentes. |
| 🔁 | **Evidence Loop** | Un defecto ya corregido y registrado como control no puede volver, aunque el agente edite los tests. | En un repositorio con controles registrados, un FAIL avisa al agente al final del turno y, donde está instalado el gate de pre-commit, frena el commit. |
| 🧾 | **Chequeo de informes** | `aiews_report.py check` compara lo que declara un Worker (archivos, commits, push, PR, tests) con Git y GitHub. | Un veredicto antes de que alguien lea el informe: PASS, REVIEW o FAIL. |
| 🔢 | **Medidor de tokens** | `tools/token_meter.py` mide tokens por sesión y por tarea de Orca a partir de las transcripciones de los propios agentes. | Una fila por tarea. Lo que no puede leer (Antigravity) aparece como UNKNOWN, nunca como cero. |
| 🧠 | **Continuidad y memoria** | El plan vive en `project/`, los aprendizajes en Agent Memory: una sesión nueva de cualquier agente arranca sabiendo qué se decidió. | Al final de cada turno avisa al agente cuando el plan y el contexto no coinciden; `aiews_continuity.py check` además falla cuando una release con tag sigue diciendo candidata. |
| 📼 | **Registro de eventos v1** | La caja negra. Una línea por evento: denegaciones, canarios, veredictos e inicios de sesión. Sin contenido, comandos, valores ni rutas. | Las líneas en `~/.aiews/events/`. |
| 🧪 | **Conjunto de regresión** | Las 15 fallas ya vividas, guardadas como tests (`evals/aiews-09500/regressions/run.py`). | 15 de 15 pasan en 0.9.500; en 0.9.400 solo pasan los 4 casos de control. |

## Una misión, de punta a punta

```mermaid
flowchart TD
    A["💡 Idea"] --> B["📝 Job Packet<br/>vos + Head of Engineering"]
    B --> C{"✅ GO<br/>tu decisión"}
    C --> D["🗺️ Plan en project/<br/>Project Orchestrator"]
    D --> E["🧭 Smart Routing<br/>elige agente, modelo, esfuerzo"]
    E --> F["🛠️ Workers<br/>una tarea acotada cada uno · guard encendido"]
    F --> G["🔍 Evidencia<br/>tests · Evidence Loop · chequeo de informes"]
    G --> H["👀 Revisión independiente<br/>otra familia de agentes"]
    H --> I{"🏁 Aceptás<br/>o redirigís"}
```

1. **Job Packet.** Vos y el Head of Engineering convierten una idea en un contrato.
2. **GO.** Vos decidís. Nada corre antes.
3. **Plan.** El Orchestrator registra el plan en `project/plans/`, así cualquier sesión de cualquier agente puede continuarlo.
4. **Ruteo y trabajo.** Smart Routing elige el Worker adecuado para cada tarea; el guard vigila cada comando de shell.
5. **Evidencia.** Los tests, el Evidence Loop y el chequeo de informes verifican lo que dice el Worker.
6. **Revisión.** Un agente de otra familia revisa el commit exacto, en solo lectura ([guía del revisor](deployment/orca/companion/reviewer-brief-template.md)).
7. **Tu decisión.** Aceptás o redirigís. Cada decisión material vuelve a vos como pregunta, nunca como sorpresa.

## Instalar, actualizar, revertir

**Instalá en un paso.** Cloná el repositorio (es privado: pedí acceso a `icaceresc/aie-ws`), abrí Claude Code, Codex o
Antigravity en esa carpeta y decí: *"Instalá AIEWS"*. El agente sigue [INSTALL.md](INSTALL.md): pregunta solo lo
necesario (por ejemplo qué bot de Orca será tu Head of Engineering), instala, verifica y te entrega los pasos que solo
vos podés hacer.

Necesitás Git, Python 3.9 o posterior (3.13 para el Evidence Loop) y al menos uno de los tres agentes, con sesión iniciada.

<details>
<summary>A mano</summary>

```text
git clone --branch v0.9.500 https://github.com/icaceresc/aie-ws.git
cd aie-ws
python -B deployment/setup/aiews_setup.py plan
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

`plan` no cambia nada. `install` respalda, aplica y verifica cada agente detectado (Codex en cada casa de Codex, la del
sistema y la de Orca) y termina con lo que solo vos podés hacer. Reemplazá `none` por el nombre de tu bot de Orca para
que sea tu Head of Engineering. Para adoptar un repositorio: `python -B deployment/setup/aiews_setup.py init --repo <path>`.
</details>

**Codex: `/hooks` después de cada actualización.**

1. En Codex, escribí `/hooks`.
2. Confiá en los hooks de `aiews-continuity`.
3. Repetilo en cada casa de Codex que uses (la del sistema y la de Orca).
4. Reiniciá las sesiones de agentes abiertas.

Hacelo de nuevo después de cada actualización que cambie un archivo del plugin (0.9.500 lo hace). Hasta entonces el
guard no corre en Codex y `verify` muestra `trust:codex` como MANUAL.

**Actualizá** desde tu clon:

```text
git fetch --tags
git checkout v0.9.500
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

**Revertí.** `python -B deployment/setup/aiews_setup.py rollback` deshace el último apply. Para volver a 0.9.400, corré
`rollback --backup <id>` por cada apply de la actualización, en orden inverso, cada uno con el `CODEX_HOME` que `install`
imprimió para él, y después `verify` desde un checkout de `v0.9.400`.

<details>
<summary>Agent Memory: pausar, deshacer, mover</summary>

- Pausar: `python -B deployment/continuity/aiews-continuity/hooks/aiews_memory.py disable` (`enable` lo deshace).
- Deshacer un cambio de memoria: `aiews_memory.py history`, después `restore <id>`, o `import` de una de las copias automáticas en `~/.aiews/memory/backups/`.
- Mover a otra computadora: `aiews_memory.py export --out <file>`, después `import <file>` allá.

Más en [deployment/continuity](deployment/continuity/README.md).
</details>

## Novedades de 0.9.500: controles que se ven funcionar

0.9.400 hizo que los controles actúen. 0.9.500 muestra que están corriendo. Además elimina veredictos falsos.

- **Confianza real en Codex.** `verify` revisa el contenido en el que Codex realmente confió, así un plugin cambiado muestra MANUAL en vez de un PASS falso.
- **Canario del guard.** `aiews-guard-canary` demuestra que el guard corre en un canal, sin depender del modelo.
- **Chequeo de informes más justo.** Un número hexadecimal en la prosa de un informe ya no da un FAIL falso; las ramas que existen solo en el remoto se leen por su ref exacta.
- **Conjunto de regresión.** 15 tests de fallas ya vividas, corridos contra 0.9.400 y la candidata.
- **Controles de cierre.** `aiews_continuity.py check` falla cuando una release con tag sigue diciendo candidata.
- **Registro de eventos v1.** La caja negra local en `~/.aiews/events/events-v1.jsonl`.
- **Guía del revisor.** Cada revisión independiente parte de una plantilla: solo lectura, SHA exacto, primero el chequeo de informes.

Detalles y mediciones: [notas de release 0.9.500](distribution/RELEASE-0.9.500.md). Versiones anteriores: [releases](https://github.com/icaceresc/aie-ws/releases) y [distribution/](distribution/).

## Límites honestos

- **El guard es una heurística, no un sandbox.** Frena los comandos conocidos y sus variantes comunes, no a un script
  decidido. Cada comando de shell paga unos 200 ms en Windows.
- **Codex necesita `/hooks`** en cada casa de Codex, de nuevo después de cada actualización que cambie un archivo del plugin.
- **Las pruebas en vivo son parciales.** El canario se vio en vivo en los tres agentes (Codex en una casa aislada); los
  controles de cierre y el registro de eventos están probados con tests, todavía no en vivo en cada agente.
- **El registro de eventos puede perder un evento** (un lock tomado, un error de disco, una casa de AIEWS que falta). AIEWS
  nunca lo lee, y nunca bloquea un control.
- **Agent Memory es experimental.** Que un agente guarde o use una memoria depende del modelo. Las memorias nunca se
  sincronizan entre computadoras.
- **Smart Routing es una heurística.** Sin ahorros medidos.
- **Solo se probó Windows 11.** Las sesiones en macOS y Linux no.
- Sin promesa de resultados correctos ni de autonomía total: los agentes todavía pueden equivocarse. AIE-WS hace que su trabajo sea acotado, visible y verificable.

## Links

- **Empezá acá:** [INSTALL.md](INSTALL.md) · [Notas de release 0.9.500](distribution/RELEASE-0.9.500.md)
- **Cómo trabaja el equipo:** [Worker Core](worker/aiews-worker.md) · [Orquestación](skills/aiews-orchestration/SKILL.md) ·
  [Perfil del Head of Engineering](deployment/orca/companion/README.md) · [Plantilla de Job Packet](deployment/orca/companion/job-packet-template.md) ·
  [Smart Routing](deployment/orca/smart-routing.md) · [Guía del revisor](deployment/orca/companion/reviewer-brief-template.md)
- **Los controles:** [Guard, continuidad, memoria y registro de eventos](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) ·
  [Conjunto de regresión](evals/aiews-09500/regressions/README.md) · [Medidor de tokens](tools/token_meter.py)
- **Orca, la casa oficial:** [Orca](https://github.com/stablyai/orca) · [AIE-WS en Orca](deployment/orca/README.md) · [Pedidos a Orca](deployment/orca/orca-requests.md)

<details>
<summary>Las diez Skills</summary>

| Skill | Para qué sirve |
|---|---|
| [aiews-orchestration](skills/aiews-orchestration/SKILL.md) | Convertir una idea en misiones acotadas y verificadas |
| [aiews-development](skills/aiews-development/SKILL.md) | Construir, depurar, revisar y probar software |
| [aiews-infrastructure](skills/aiews-infrastructure/SKILL.md) | Operaciones, despliegue y confiabilidad |
| [aiews-cybersecurity](skills/aiews-cybersecurity/SKILL.md) | Seguridad defensiva: modelos de amenazas, revisión de accesos, endurecimiento |
| [data-analysis](skills/data-analysis/SKILL.md) | Métricas, tableros y BI |
| [data-dictionary](skills/data-dictionary/SKILL.md) | Qué significan los datos de origen: granularidad, tiempo, linaje |
| [data-engineering](skills/data-engineering/SKILL.md) | Pipelines, modelos de datos y calidad de datos |
| [data-science](skills/data-science/SKILL.md) | Experimentos, inferencia estadística y modelos predictivos |
| [presentation-design](skills/presentation-design/SKILL.md) | Presentaciones construidas a partir de evidencia |
| [skill-engineering](skills/skill-engineering/SKILL.md) | Crear y mantener Skills |
</details>

> **Make it exist. Make it work. Make it better.**
>
> Rigor, sin burocracia · Excelencia, sin perfección · Autonomía, sin irresponsabilidad
>
> *Que exista. Que funcione. Que mejore.*

**Créditos y licencia.** AIE-WS: [Licencia MIT](LICENSE). Íconos de banderas: [lipis/flag-icons](https://github.com/lipis/flag-icons) ([MIT](docs/flags/LICENSE)).
Project Persistence adapta ideas de [Planning with Files](https://github.com/OthmanAdi/planning-with-files) (MIT).
Agent Memory se inspiró en [Engram](https://github.com/Gentleman-Programming/engram) (MIT); AIE-WS no depende de él ni contiene su código.
