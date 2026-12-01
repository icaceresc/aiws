<p align="center">
  <a href="README.md"><img src="docs/flags/gb.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.md">English</a> &nbsp;·&nbsp;
  <a href="README.es.md"><img src="docs/flags/py.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.es.md"><b>Español</b></a> &nbsp;·&nbsp;
  <a href="README.de.md"><img src="docs/flags/de.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.de.md">Deutsch</a><br>
  <a href="README.ja.md"><img src="docs/flags/jp.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ja.md">日本語</a> &nbsp;·&nbsp;
  <a href="README.zh.md"><img src="docs/flags/cn.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.zh.md">中文</a> &nbsp;·&nbsp;
  <a href="README.ru.md"><img src="docs/flags/ru.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/hero-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/hero-dark.svg">
    <img src="docs/hero-dark.svg" alt="AIWS 0.9.501, el AI Work System: Human Driven, AI Powered, Evidence Verified. Un panel de control con siete luces testigo encendidas." width="100%">
  </picture>
</p>

<p align="center">
  <img alt="Versión 0.9.501" src="https://img.shields.io/badge/version-0.9.501-AC009B?style=flat-square">
  <img alt="Agentes: Claude Code, Codex, Antigravity" src="https://img.shields.io/badge/agents-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Antigravity-6B4A78?style=flat-square">
  <img alt="Casa: Orca" src="https://img.shields.io/badge/home-Orca-CF02C0?style=flat-square">
  <img alt="Probado en Windows 11" src="https://img.shields.io/badge/tested-Windows%2011-0078D4?style=flat-square">
  <img alt="Licencia MIT" src="https://img.shields.io/badge/license-MIT-lightgrey?style=flat-square">
</p>

# AIWS — AI Work System

## El problema que resuelve

Los agentes de IA escriben código rápido, pero dicen "listo" sin pruebas, se salen del alcance y olvidan todo entre sesiones.

AI Work System (AIWS) te hace CEO de un equipo de ingeniería de IA: cada misión tiene un contrato escrito y cada resultado vuelve con evidencia.

Sus controles funcionan como alarmas con luz testigo: no solo existen, te muestran que están encendidos.

AIWS no es una aplicación nueva. Se instala en los agentes que ya usás: Claude Code, Codex y Antigravity. Agrega
instrucciones, Skills y unos pocos hooks pequeños. En los comandos se escribe `aiews`. Es el primer producto de AIE (AIE =
Analytics, Intelligence and Engineering).

Antes AIEWS (0.9.300–0.9.500): la carpeta de datos `~/.aiews`, los ids de plugin `aiews` y `aiews-continuity` y los nombres de las Skills conservan esa grafía, así que las instalaciones existentes se actualizan en su lugar.

## Tu equipo de ingeniería de IA

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/hierarchy-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/hierarchy-dark.svg">
    <img src="docs/hierarchy-dark.svg" alt="Cuatro niveles: Human (CEO), Head of Engineering (perfil Strategic Companion, tu alias en Orca), un Project Orchestrator por misión y Workers en Claude Code, Codex o Antigravity. El Job Packet y el GO bajan; la evidencia y los informes suben." width="600">
  </picture>
</p>

- 👤 **Human** — El CEO. Fija el objetivo, da el GO, acepta el resultado.
- 🧭 **Head of Engineering** — Tu bot principal en Orca, la casa oficial de AIWS. Desarrolla la idea con vos, escribe el **Job Packet**, inicia un Orchestrator después de tu GO y revisa sus informes contra la evidencia.<br>
  ⛔ *Nunca:* Ejecutar el trabajo.
- 🗺️ **Project Orchestrator** — Uno por misión. Escribe el plan, elige cada Worker con **Smart Routing**, verifica la evidencia.<br>
  ⛔ *Nunca:* Ampliar el alcance.
- 🛠️ **Workers** — Hacen una tarea acotada, la verifican localmente, informan con evidencia.<br>
  ⛔ *Nunca:* Aceptar su propio trabajo.

- **Head of Engineering** es un rol, no un programa. Elegís un bot de Orca para ese rol (`install --orca-bot <name>`). El
  bot conserva el nombre que le diste, por ejemplo Punky. AIWS instala el rol como su perfil *Strategic Companion*.
- **Job Packet**: el contrato de la misión: objetivo, alcance, qué puede y qué no puede cambiar, verificaciones, condiciones
  para parar y las decisiones que siguen siendo tuyas ([plantilla](deployment/orca/companion/job-packet-template.md)).
- **Smart Routing**: una tabla mantenida que sugiere agente, modelo y esfuerzo para cada tipo de tarea, y siempre pone una
  revisión independiente en otra familia de agentes ([tabla](deployment/orca/smart-routing.md)). Una heurística, no un óptimo medido.
- **Tres agentes**: Claude Code, Codex y Antigravity. OpenCode se quitó en 0.9.400; `plan` lista sus restos como limpieza opcional y no cambia nada.

## Alarmas con luz testigo: sensores que demuestran que funcionan

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/controls-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/controls-dark.svg">
    <img src="docs/controls-dark.svg" alt="Un panel de control con siete tarjetas encendidas: guard, Evidence Loop, chequeo de informes, medidor de tokens, continuidad y memoria, registro de eventos v1 y conjunto de regresión, cada una con la prueba de que corre." width="600">
  </picture>
</p>

Cada control no solo existe. Te muestra que está encendido.

- 🛡️ **Guard** — Antes de que corra un comando de shell, deniega listar el entorno, desactivar un sandbox, saltear los hooks de Git o matar procesos por nombre.<br>
  💡 *Luz testigo:* `aiews-guard-canary` recibe respuesta solo cuando el guard está corriendo. Visto en vivo en los tres agentes.
- 🔁 **Evidence Loop** — Corre los tests de confianza en un proceso aparte, junto con los controles registrados para defectos ya corregidos. Cuando corre, un defecto cubierto que vuelve queda detectado, aunque el agente edite los tests.<br>
  💡 *Luz testigo:* Un veredicto: PASS, REVIEW o FAIL. En un repositorio con controles registrados, un FAIL avisa al agente al final del turno (un chequeo lento avisa en un turno posterior); el gate de pre-commit, opcional, rechaza un commit con FAIL (REVIEW pasa: vos decidís al integrar).
- 🧾 **Chequeo de informes** — `aiews_report.py check` compara lo que declara un Worker (archivos, commits, push, PR) con Git y GitHub, y corre los comandos de test que aporta el Orchestrator.<br>
  💡 *Luz testigo:* Un veredicto antes de que alguien lea el informe: PASS, REVIEW o FAIL.
- 🔢 **Medidor de tokens** — `tools/token_meter.py` mide tokens por sesión y por tarea de Orca a partir de las transcripciones de los propios agentes.<br>
  💡 *Luz testigo:* Una fila por tarea de Orca (o por sesión sin id de tarea) entre las sesiones que puede leer. Antigravity se informa aparte como UNKNOWN, nunca como cero.
- 🧠 **Continuidad y memoria** — El plan queda en disco en `project/`, los aprendizajes en Agent Memory. Donde corren los hooks de AIWS (en Codex, solo después de `/hooks`), una sesión nueva de cualquier agente arranca con el plan activo y las memorias del proyecto; un plan demasiado grande para el presupuesto de inicio se reemplaza por un aviso con su ruta.<br>
  💡 *Luz testigo:* Al final de cada turno los hooks avisan al agente cuando el plan y el contexto no coinciden; `aiews_continuity.py check` además falla cuando una release con tag local sigue diciendo candidata (corré antes `git fetch --tags`).
- 📼 **Registro de eventos v1** — La caja negra. Una línea por evento: denegaciones, canarios, veredictos e inicios de sesión. Sin contenido, comandos, valores ni rutas.<br>
  💡 *Luz testigo:* Las líneas en `~/.aiews/events/`.
- 🧪 **Conjunto de regresión** — 15 casos de test de fallas ya vividas: 11 regresiones y 4 controles de comportamiento que ya era correcto (`evals/aiews-09500/regressions/run.py`).<br>
  💡 *Luz testigo:* 15 de 15 pasan en 0.9.500; en 0.9.400 solo pasan los 4 controles.

## Una misión, de punta a punta

```mermaid
flowchart TD
    A["💡 Idea"] --> B["📝 Job Packet<br/>vos + Head of Engineering"]
    B --> C(["✅ GO<br/>tu decisión"])
    C --> D["🗺️ Plan en project/<br/>Project Orchestrator"]
    D --> E["🧭 Smart Routing<br/>elige agente, modelo, esfuerzo"]
    E --> F["🛠️ Workers<br/>una tarea acotada cada uno · guard encendido"]
    F --> G["🔍 Evidencia<br/>tests · Evidence Loop · chequeo de informes"]
    G --> H["👀 Revisión independiente<br/>otra familia de agentes"]
    H --> I(["🏁 Aceptás<br/>o redirigís"])
```

1. **Job Packet.** Vos y el Head of Engineering convierten una idea en un contrato.
2. **GO.** Vos decidís. Nada corre antes.
3. **Plan.** El Orchestrator registra el plan en `project/plans/`, así otra sesión, de cualquier agente, puede continuar desde ahí.
4. **Ruteo y trabajo.** Smart Routing elige el Worker adecuado para cada tarea; donde corren los hooks de AIWS, el guard revisa cada comando de shell.
5. **Evidencia.** Los tests y el Evidence Loop verifican el código; el chequeo de informes compara lo que afirma el Worker con Git y GitHub.
6. **Revisión.** Un agente de otra familia revisa el commit exacto, en solo lectura ([guía del revisor](deployment/orca/companion/reviewer-brief-template.md)).
7. **Tu decisión.** Aceptás o redirigís. Lo que el Job Packet te reserva vuelve a vos como pregunta; las demás decisiones siguen la autoridad que da el Job Packet.

## Instalar, actualizar, revertir

**Instalá en un paso.** Cloná el repositorio (es privado: pedí acceso a `icaceresc/aiws`), abrí Claude Code, Codex o
Antigravity en esa carpeta y decí: *"Instalá AIWS"*. El agente sigue [INSTALL.md](INSTALL.md): pregunta solo lo
necesario (por ejemplo qué bot de Orca será tu Head of Engineering), instala, verifica y te entrega los pasos que solo
vos podés hacer.

Necesitás Git, Python 3.9 o posterior (3.13 para el Evidence Loop) y al menos uno de los tres agentes, con sesión iniciada.

<details>
<summary>A mano</summary>

```text
git clone --branch v0.9.501 https://github.com/icaceresc/aiws.git
cd aiws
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

Hacelo de nuevo después de cada actualización que cambie un archivo del plugin (0.9.501 lo hace). Hasta entonces el
guard no corre en Codex y `verify` muestra `trust:codex` como MANUAL.

**Actualizá** desde tu clon. Reemplazá `none` por el nombre de tu bot de Orca para que también se actualice su perfil de Head of Engineering; usá `none` solo sin Orca o sin un bot elegido:

```text
git fetch --tags
git checkout v0.9.501
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

**Revertí.** `install` termina imprimiendo los comandos que lo deshacen (`To undo this install`), con la casa de Codex
donde hace falta: corré esos. Para volver a 0.9.400, corré `rollback --backup <id>`
por cada apply de la actualización, en orden inverso, cada uno con el `CODEX_HOME` que `install` imprimió para él, y
después `verify` desde un checkout de `v0.9.400`.

<details>
<summary>Agent Memory: pausar, deshacer, mover</summary>

- Pausar: `python -B deployment/continuity/aiews-continuity/hooks/aiews_memory.py disable` (`enable` lo deshace). Los comandos siguientes llevan el mismo prefijo.
- Recuperar una memoria olvidada o absorbida por un merge: `history`, después `restore <id>` (lo que el merge cambió en la memoria conservada queda). Importar una copia automática de `~/.aiews/memory/backups/` reemplaza el almacén completo.
- Mover a otra computadora: `export --out <file>` (también escribe `<file>.json`), copiá los dos archivos y después corré `import --merge <file>` allá. Sin `--merge`, `import` reemplaza el almacén (después de guardar una copia).

Más en [deployment/continuity](deployment/continuity/README.md).
</details>

## Novedades de 0.9.501: otra vez AI Work System, Smart Routing al día

Un lanzamiento de parche pequeño sobre 0.9.500; los controles son los mismos.

- **AI Work System (AIWS).** El producto recupera su nombre; los identificadores y la carpeta de datos quedan igual, así que actualizar no necesita migración.
- **Smart Routing desde los catálogos reales.** La tabla de ruteo sigue los modelos que ofrece hoy cada agente instalado (Claude Code, Codex, Antigravity), lee el margen de 5 horas y semanal donde un agente lo informa (`orca account list`, `agy -p /usage`), y marca el resto como UNKNOWN.

Detalles: [notas de release 0.9.501](distribution/RELEASE-0.9.501.md).

## Novedades de 0.9.500: controles que se ven funcionar

0.9.400 hizo que los controles actúen. 0.9.500 muestra que están corriendo. Además elimina veredictos falsos.

- **Confianza real en Codex.** `verify` revisa el contenido en el que Codex realmente confió, así un plugin cambiado muestra MANUAL en vez de un PASS falso.
- **Canario del guard.** `aiews-guard-canary` demuestra que el guard corre en un canal, sin depender del modelo.
- **Chequeo de informes más justo.** Un número hexadecimal en la prosa de un informe ya no da un FAIL falso; las ramas que existen solo en el remoto se leen por su ref exacta.
- **Conjunto de regresión.** 15 casos de test de fallas ya vividas (11 regresiones, 4 controles), corridos contra 0.9.400 y la candidata.
- **Controles de cierre.** `aiews_continuity.py check` falla cuando una release con tag local sigue diciendo candidata (corré antes `git fetch --tags`).
- **Registro de eventos v1.** La caja negra local en `~/.aiews/events/events-v1.jsonl`.
- **Guía del revisor.** Cada revisión independiente parte de una plantilla: solo lectura, SHA exacto, primero el chequeo de informes.

Detalles y mediciones: [notas de release 0.9.500](distribution/RELEASE-0.9.500.md). Versiones anteriores: [releases](https://github.com/icaceresc/aiws/releases) y [distribution/](distribution/).

## Límites honestos

- **El guard es una heurística, no un sandbox.** Frena los comandos conocidos y sus variantes comunes, no a un script
  decidido. Cada comando de shell paga unos 200 ms en Windows.
- **Codex necesita `/hooks`** en cada casa de Codex, de nuevo después de cada actualización que cambie un archivo del plugin.
- **Las pruebas en vivo son parciales.** El canario se vio en vivo en los tres agentes (Codex en una casa aislada); los
  controles de cierre y el registro de eventos están probados con tests, todavía no en vivo en cada agente.
- **El registro de eventos puede perder un evento** (un lock tomado, un error de disco, una casa de AIWS que falta). AIWS
  nunca lo lee, y nunca bloquea un control.
- **Agent Memory es experimental.** Que un agente guarde o use una memoria depende del modelo. Las memorias nunca se
  sincronizan entre computadoras.
- **Smart Routing es una heurística.** Sin ahorros medidos.
- **Solo se probó Windows 11.** Las sesiones en macOS y Linux no.
- Sin promesa de resultados correctos ni de autonomía total: los agentes todavía pueden equivocarse. AIWS hace que su trabajo sea acotado, visible y verificable.

## Links

- **Empezá acá:** [INSTALL.md](INSTALL.md) · [Notas de release 0.9.501](distribution/RELEASE-0.9.501.md)
- **Cómo trabaja el equipo:** [Worker Core](worker/aiews-worker.md) · [Orquestación](skills/aiews-orchestration/SKILL.md) ·
  [Perfil del Head of Engineering](deployment/orca/companion/README.md) · [Plantilla de Job Packet](deployment/orca/companion/job-packet-template.md) ·
  [Smart Routing](deployment/orca/smart-routing.md) · [Guía del revisor](deployment/orca/companion/reviewer-brief-template.md)
- **Los controles:** [Guard, continuidad, memoria y registro de eventos](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) ·
  [Conjunto de regresión](evals/aiews-09500/regressions/README.md) · [Medidor de tokens](tools/token_meter.py)
- **Orca, la casa oficial:** [Orca](https://github.com/stablyai/orca) · [AIWS en Orca](deployment/orca/README.md) · [Pedidos a Orca](deployment/orca/orca-requests.md)

<details>
<summary>Las diez Skills</summary>

- [aiews-orchestration](skills/aiews-orchestration/SKILL.md) — Convertir una idea en misiones acotadas y verificadas
- [aiews-development](skills/aiews-development/SKILL.md) — Construir, depurar, revisar y probar software
- [aiews-infrastructure](skills/aiews-infrastructure/SKILL.md) — Operaciones, despliegue y confiabilidad
- [aiews-cybersecurity](skills/aiews-cybersecurity/SKILL.md) — Seguridad defensiva: modelos de amenazas, revisión de accesos, endurecimiento
- [data-analysis](skills/data-analysis/SKILL.md) — Métricas, tableros y BI
- [data-dictionary](skills/data-dictionary/SKILL.md) — Qué significan los datos de origen: granularidad, tiempo, linaje
- [data-engineering](skills/data-engineering/SKILL.md) — Pipelines, modelos de datos y calidad de datos
- [data-science](skills/data-science/SKILL.md) — Experimentos, inferencia estadística y modelos predictivos
- [presentation-design](skills/presentation-design/SKILL.md) — Presentaciones construidas a partir de evidencia
- [skill-engineering](skills/skill-engineering/SKILL.md) — Crear y mantener Skills
</details>

> **Make it exist. Make it work. Make it better.**
>
> Rigor, sin burocracia · Excelencia, sin perfección · Autonomía, sin irresponsabilidad
>
> *Que exista. Que funcione. Que mejore.*

**Créditos y licencia.** AIWS: [Licencia MIT](LICENSE). Íconos de banderas: [lipis/flag-icons](https://github.com/lipis/flag-icons) ([MIT](docs/flags/LICENSE)).
Project Persistence adapta ideas de [Planning with Files](https://github.com/OthmanAdi/planning-with-files) (MIT).
Agent Memory se inspiró en [Engram](https://github.com/Gentleman-Programming/engram) (MIT); AIWS no depende de él ni contiene su código.
