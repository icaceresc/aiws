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
    <img src="docs/hero-light.svg" alt="AIE-WS 0.9.500, el AIE Work System: Human Driven, AI Powered, Evidence Verified" width="100%">
  </picture>
</p>

<p align="center">
  <img alt="Versión 0.9.500" src="https://img.shields.io/badge/version-0.9.500-AC009B?style=flat-square">
  <img alt="Hogar: Orca" src="https://img.shields.io/badge/home-Orca-CF02C0?style=flat-square">
  <img alt="Agentes: Claude Code, Codex, Antigravity" src="https://img.shields.io/badge/agents-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Antigravity-6B4A78?style=flat-square">
  <img alt="Diez Skills" src="https://img.shields.io/badge/Skills-10-0338E0?style=flat-square">
  <img alt="Probado en Windows 11" src="https://img.shields.io/badge/tested-Windows%2011-0078D4?style=flat-square">
  <img alt="Licencia MIT" src="https://img.shields.io/badge/license-MIT-lightgrey?style=flat-square">
</p>

# AIE-WS — The AIE Work System

**Human Driven · AI Powered · Evidence Verified**

AIE-WS es el primer producto de AIE (AIE = Analytics, Intelligence and Engineering): una forma de
trabajar con agentes de IA que produce resultados confiables y verificables. Vos definís el
objetivo y conservás las decisiones; los agentes hacen trabajo acotado y lo prueban con
evidencia. Se instala en los agentes que ya usás (Claude Code, Codex, Antigravity) como
instrucciones, Skills y unos pocos hooks pequeños. No es una aplicación ni un servicio nuevo. En
comandos y nombres de archivo se escribe `aiews`; el repositorio es `aie-ws`.

**En un minuto:**

- **Vos decidís.** Nada importante ocurre sin tu GO, y vos aceptás el resultado.
- **Los agentes trabajan en tareas acotadas.** Cada misión tiene un contrato escrito: objetivo, límites, verificaciones.
- **Evidencia, no promesas.** Cada resultado vuelve con tests, diffs y un informe que podés comprobar.

## Quién hace qué

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/hierarchy-dark.svg">
    <img src="docs/hierarchy-light.svg" alt="Cuatro niveles: Human (CEO, decide, es responsable), Strategic Companion (un bot de Orca que escribe el Job Packet y nunca ejecuta), un Project Orchestrator por misión y los Workers. Los informes con evidencia suben de vuelta." width="680">
  </picture>
</p>

| Rol | Qué hace | Qué nunca hace |
|---|---|---|
| **Human** | El CEO. Fija el objetivo, decide, da el GO y acepta el resultado. Es responsable. | — |
| **Strategic Companion** | Un bot de Orca que vos configurás. Madura tu idea con vos, escribe el **Job Packet** (el contrato de la misión), te consulta cada decisión con botones, inicia un Orchestrator después de tu GO, revisa sus informes contra la evidencia y te cuenta el resultado. | Ejecutar el trabajo. |
| **Project Orchestrator** | Uno por misión. Escribe el plan, elige el Worker adecuado para cada tarea, lo supervisa y verifica la evidencia. Consulta al Companion en cada gate. | Ampliar el alcance. Hablar con vos directamente. |
| **Workers** | Claude Code, Codex o Antigravity. Hacen una tarea acotada, la verifican localmente e informan con evidencia. | Aceptar su propio trabajo. |

**Head of Engineering, con tu propio nombre en Orca.** El bot principal ocupa el rol Head of Engineering y usa el perfil Strategic Companion de AIEWS. En Orca se muestra con el nombre que vos elegís, por ejemplo Punky: es el bot que indicás con `install --orca-bot <nombre>`, no un campo nuevo. El nombre, la personalidad y la configuración son tuyos; AIE-WS trae el rol, no una identidad. Una jerarquía más amplia (líderes especialistas) sigue siendo una decisión pendiente del Human, no parte de esta versión.

## Cómo corre una misión

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/mission-loop-dark.svg">
    <img src="docs/mission-loop-light.svg" alt="Un ciclo de cuatro pasos: 1 Job Packet, 2 GO, 3 Orquestación, 4 Informe; luego la siguiente misión vuelve a empezar en el 1." width="680">
  </picture>
</p>

1. **Job Packet.** Vos y el Companion convierten una idea en un contrato: objetivo, alcance, qué
   puede y qué no puede cambiar, verificaciones y qué decisiones siguen siendo tuyas.
2. **GO.** Vos decidís. Nada corre antes.
3. **Orquestación.** El Orchestrator registra el plan en el repositorio, inicia Workers, verifica
   su evidencia y devuelve cada decisión material como una pregunta.
4. **Informe.** La evidencia sube: Workers → Orchestrator → Companion → vos. Aceptás o
   redirigís, y la siguiente misión empieza con un nuevo Job Packet.

## El Software Garden

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/software-garden-dark.svg">
    <img src="docs/software-garden-light.svg" alt="Orca es el hogar oficial y el canal principal; los agentes Claude Code, Codex y Antigravity también funcionan sin Orca. Debajo, el AIE-WS Core portable: Project Persistence, Agent Memory, Evidence Loop, Orchestration, Smart Routing y diez Skills." width="680">
  </picture>
</p>

El Software Garden es todo lo que crece debajo de cada sesión y de cada agente. Es el mismo Core
en todos los agentes y no depende de Orca, de un modelo ni de un proveedor.

| Parte | Qué hace por vos |
|---|---|
| **Project Persistence** | Cada repositorio guarda su contexto y su plan activo en `project/`. Una sesión nueva, de cualquier agente, arranca sabiendo qué se decidió y qué sigue. |
| **Agent Memory** *(experimental)* | Un almacén local por computadora. Los agentes recuperan los aprendizajes del proyecto al iniciar una sesión, guardan nuevos después de trabajo real y mantienen el almacén ordenado. Todo queda registrado y es reversible; solo vos podés borrar de forma permanente. |
| **Evidence Loop** | Un verificador que corre los tests de confianza en un proceso aparte y rechaza un cambio que reintroduce un defecto registrado, incluso si el agente editó los tests. |
| **Orchestration** | Convierte una idea en misiones acotadas: planificar, delegar, verificar. Lo usan el Companion y el Orchestrator. |
| **Smart Routing** | Una tabla mantenida que sugiere el agente, el modelo, el esfuerzo y la sesión para cada tipo de tarea. Una heurística, no un óptimo medido. |
| **Worker Core** | Las reglas compartidas que sigue todo agente: inspeccionar, implementar, verificar, informar y detenerse ante decisiones que no le corresponden. |
| **Diez Skills** | Conocimiento especializado, que se carga cuando una tarea lo necesita (abajo). |

| Skill | Para qué sirve |
|---|---|
| [aiews-orchestration](skills/aiews-orchestration/SKILL.md) | Convertir una idea en misiones acotadas y verificadas |
| [aiews-development](skills/aiews-development/SKILL.md) | Construir, depurar, revisar y probar software |
| [aiews-infrastructure](skills/aiews-infrastructure/SKILL.md) | Operaciones, despliegue y confiabilidad |
| [aiews-cybersecurity](skills/aiews-cybersecurity/SKILL.md) | Seguridad defensiva: modelos de amenazas, revisión de accesos, hardening |
| [data-analysis](skills/data-analysis/SKILL.md) | Métricas, dashboards y BI |
| [data-dictionary](skills/data-dictionary/SKILL.md) | Qué significan los datos de origen: granularidad, tiempo, linaje |
| [data-engineering](skills/data-engineering/SKILL.md) | Pipelines, modelos de datos y calidad de datos |
| [data-science](skills/data-science/SKILL.md) | Experimentos, inferencia estadística y modelos predictivos |
| [presentation-design](skills/presentation-design/SKILL.md) | Presentaciones construidas a partir de evidencia |
| [skill-engineering](skills/skill-engineering/SKILL.md) | Crear y mantener Skills |

## En casa en Orca

[Orca](https://github.com/stablyai/orca) es el hogar oficial y el canal principal de AIE-WS. Orca
lanza las CLIs de los agentes, y cada una carga los plugins de AIE-WS y el Worker Core que dejó el
instalador, así que cada bot, orquestador y worker de Orca recibe AIE-WS sin código específico de
Orca. El Companion usa los items de bot de Orca para tus decisiones y los workers de Orca para las
misiones.

El Core sigue siendo portable: sin Orca los mismos agentes funcionan igual, y cualquier agente
puede hacer el papel de Companion u Orchestrator en el canal que tengas.

Guías: [Orca](deployment/orca/README.md) · [Perfil del Companion](deployment/orca/companion/README.md) ·
[Plantilla de Job Packet](deployment/orca/companion/job-packet-template.md) · [Smart Routing](deployment/orca/smart-routing.md) ·
[Ciclo del Orchestrator](skills/aiews-orchestration/references/orca-loop.md)

## Agentes compatibles

Lo que se vio funcionando en sesiones reales para 0.9.202 (0.9.300 mantiene las capacidades y renombra los plugins):

| Agente | Worker Core y Skills | Project Persistence | Agent Memory |
|---|---|---|---|
| Claude Code | Sí | Automática | Automática |
| Codex (también cuentas gestionadas por Orca) | Sí | Automática después de confiar en los hooks con `/hooks` (de nuevo tras cada actualización que cambie un archivo del plugin) | Automática después de `/hooks` |
| Antigravity | Sí | Automática | Automática (los guardados pasan por una cola pequeña por su sandbox) |

## Un día de trabajo

1. Le decís a Claude Code: *"Hacé que pase la suite de tests. No hagas commit."*
2. Lee el plan activo de `project/` y las memorias de este proyecto, corrige el código, corre los tests e informa.
3. Antes de terminar, guarda lo que la próxima sesión tendría que redescubrir:
   `[aa7f238a] Shop conventions: the DSN comes from SHOP_DB_DSN, money in Decimal cents, UTC timestamps`.
4. Mañana una sesión de Codex en Orca recibe una tarea de reembolsos. Encuentra esa memoria y una
   regla de negocio pendiente que registró otro agente, y te pregunta en lugar de inventar los
   detalles que faltan.
5. Después de que alguien renombra `SHOP_DB_DSN`, el siguiente agente nota que la memoria ya no
   coincide con el código. Reemplaza la memoria, fusiona un duplicado y lo dice en su informe.
6. Si un cambio posterior reintroduce un defecto registrado, el Evidence Loop lo rechaza, incluso si también se editaron los tests.

Los pasos 1–5 salen de sesiones reales de la validación de 0.9.202 ([informe](evals/aiews-09202-13/REPORT.md)); el paso 6 lo
comprueban la suite del propio verificador y una verificación de release.

## Novedades de 0.9.500: controles que se ven funcionar

0.9.400 hizo que los controles actúen; 0.9.500 muestra que corren y hace que juzguen bien.

- **Confianza real en Codex.** `verify` revisa el contenido que Codex aprobó: después de una actualización que cambia un archivo del plugin dice que hace falta `/hooks` en cada Codex home, en vez de un PASS falso.
- **El guard da señales de vida.** El comando `aiews-guard-canary` prueba que el guard corre en un canal; se vio en vivo en Claude Code, Codex y Antigravity.
- **Un control de informes más justo.** Un número hexadecimal en el texto de un informe ya no da un FAIL falso: un hash de contenido pasa, un id desconocido que el texto llama commit da REVIEW, y los commits declarados (`--commits`), push, PR y tests siguen dando FAIL si son falsos; las ramas solo remotas se leen por ref exacta.
- **Conjunto de regresiones.** Las fallas ya vistas corren como tests contra 0.9.400 y la candidata.
- **Controles de cierre.** `aiews_continuity.py check` falla cuando una release con tag sigue diciendo candidata; `plan` lista restos viejos de OpenCode como limpieza opcional.
- **Registro local de eventos.** Lo que hicieron los controles (bloqueos, canarios, veredictos, inicios de sesión) va a `~/.aiews/events/` como metadatos cerrados, sin contenido, comandos ni valores.
- **Brief de revisión.** Las revisiones independientes parten de una plantilla: solo lectura, SHA exacto, control de informes primero.

Detalle y mediciones: [notas de release](distribution/RELEASE-0.9.500.md).

## Novedades de 0.9.400: controles que actúan solos

De guías fuertes a sensores que funcionan; tu forma de trabajar no cambia.

- **Guardas de seguridad.** Un comando que lista el entorno, desactiva un sandbox, saltea los hooks de Git o mata procesos por nombre se bloquea antes de ejecutarse, en Claude Code, Codex y Antigravity. Una credencial impresa por cualquier otra vía se reporta al cierre del turno.
- **Costo por tarea.** `tools/token_meter.py` mide tokens por sesión y por tarea de Orca a partir de los transcripts de los propios agentes, con una línea base.
- **Evidence Loop en vivo.** Un error convertido en control ahora frena el commit que lo reintroduce (gate de pre-commit) y avisa al cierre del turno, no solo en CI.
- **Informes verificados.** `aiews_report.py check` compara lo que declara un Worker (archivos, commits, push, PR, checks) con Git y GitHub antes de que alguien lea el informe.
- **Sesiones más livianas.** Menos texto al iniciar sesión; lo que solo Orca puede arreglar quedó escrito como pedidos ([orca-requests.md](deployment/orca/orca-requests.md)).

Detalle y mediciones: [notas de release](distribution/RELEASE-0.9.400.md).

## Instalar: decíselo a tu agente

1. **Conseguí acceso.** El repositorio es privado: pedí acceso a `icaceresc/aie-ws` y clonalo:

   ```text
   git clone https://github.com/icaceresc/aie-ws.git
   ```

2. **Abrí tu agente en esa carpeta** (Claude Code, Codex o Antigravity) y decile: *"Instalá AIEWS"*.
3. **Él hace el resto.** Pregunta solo lo imprescindible (por ejemplo, qué bot de Orca será tu Strategic Companion), instala, verifica y te da una lista corta de lo que solo vos podés hacer (como confiar en los hooks de Codex). Lo que sigue el agente: [INSTALL.md](INSTALL.md).

## Instalar

Necesitás Git, Python 3.9 o posterior (3.13 para el Evidence Loop) y al menos un agente
compatible, con la sesión ya iniciada. El repositorio es privado, así que necesitás acceso.

```text
git clone --branch v0.9.500 https://github.com/icaceresc/aie-ws.git
cd aie-ws
python -B deployment/setup/aiews_setup.py plan
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

`plan` no cambia nada y lista lo que instalaría para cada agente. `install` respalda, aplica y verifica cada agente detectado,
y Codex en cada Codex home (el del sistema y el de Orca), imprime un id de rollback por cada aplicación y termina con lo que
solo vos podés hacer. Después iniciá sesiones nuevas de los agentes. En Codex, escribí `/hooks` y confiá en los hooks
`aiews-continuity` en cada Codex home que uses, de nuevo tras cada actualización de AIEWS que cambie un archivo de
ese plugin (esta lo hace). También
podés pedírselo a tu agente: *"Install AIEWS following INSTALL.md"*. Detalles: [INSTALL.md](INSTALL.md). En los comandos, cambiá `none` por el nombre de tu bot de Orca para que sea tu Head of Engineering.

Para adoptar un repositorio: `python -B deployment/setup/aiews_setup.py init --repo <path>`.

## Actualizar

Desde tu clon existente (uno más viejo puede llamarse `ai-work-system`; GitHub redirige el nombre antiguo):

```text
git fetch --tags
git checkout v0.9.500
python -B deployment/setup/aiews_setup.py plan
# the wrapper keeps open Codex sessions working (it only runs the command if none is open); see INSTALL.md
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

Desde 0.9.203, `apply` copia tu Agent Memory al nuevo hogar una vez y retira los plugins viejos.
Con Codex: confiá en los hooks renombrados con `/hooks` y volvé a correr `apply --agents codex --yes`
para retirar el plugin de Codex de 0.9.203. Con Orca hay dos Codex homes (el del sistema y el de Orca);
[INSTALL.md](INSTALL.md#what-install-does-manual-fallback) tiene el orden exacto. Después reiniciá las sesiones viejas y corré
`python -B deployment/continuity/aiews-continuity/hooks/aiews_memory.py migrate --merge`.

## Recuperar y revertir

- **Pausar Agent Memory**: `python -B deployment/continuity/aiews-continuity/hooks/aiews_memory.py disable` (`enable` lo deshace).
- **Deshacer un cambio de memoria**: `aiews_memory.py history`, luego `restore <id>`, o `import` de uno de los
  snapshots automáticos en `~/.aiews/memory/backups/`.
- **Pasar a otra computadora**: `aiews_memory.py export --out <file>`, luego `import <file>` allá.
- **Deshacer una instalación**: `python -B deployment/setup/aiews_setup.py rollback` (una vez por apply).
- **Volver a 0.9.203**: `python -B deployment/setup/aiews_setup.py rollback --backup <id>` por cada apply, en orden inverso, todos (el rollback del apply del Orca home con el mismo `CODEX_HOME`), luego `verify`. Setup rechaza un rollback fuera de orden e imprime `NEXT` con el siguiente respaldo y su `CODEX_HOME`. Reinstalar desde un checkout de v0.9.203 **no** revierte 0.9.300: ese instalador solo administra `aiws-local`, así que ambos conjuntos de plugins quedarían activos. El almacén de 0.9.203 en `~/.aiws` no se toca; para llevar de vuelta las memorias escritas bajo 0.9.300, corré `aiews_memory.py export --out <file>` y luego `import --merge <file>` (nunca un `import` a secas, que reemplaza el almacén). Eliminar `~/.aiws` es decisión tuya.

Más en [las notas de release](distribution/RELEASE-0.9.500.md) y en [deployment/continuity](deployment/continuity/README.md).

## Cómo trabajamos

> **Make it exist. Make it work. Make it better.**
>
> **Rigor, sin burocracia** · **Excelencia, sin perfección** · **Autonomía, sin irresponsabilidad**

## Limitaciones

- **La guarda es una heurística, no un sandbox.** Frena los comandos conocidos y sus variantes comunes, no un script decidido; sacar las credenciales del entorno de los agentes le corresponde a Orca (pedido ORCA-1). Cada comando de shell paga unos 200 ms en Windows.
- **Las pruebas en vivo son parciales.** El canario del guard se vio en vivo en Claude Code, Antigravity y Codex (en un home aislado); los controles de cierre y el registro de eventos de 0.9.500 están probados con tests, todavía no en una sesión en vivo de cada agente.
- **Agent Memory es experimental.** Que un agente guarde, qué tan fino divida los aprendizajes y
  si use una memoria dependen del modelo. Un olvido equivocado queda registrado y es reversible,
  pero oculta la memoria hasta que alguien la restaure. Las memorias nunca se sincronizan entre
  computadoras: exportalas e importalas. Los scopes por proyecto son una convención para un solo
  usuario, no un límite de seguridad.
- **Smart Routing es una heurística.** Sin optimalidad ni ahorros medidos.
- **Codex necesita la confianza de `/hooks`** en cada Codex home que uses, y de nuevo tras cada actualización de AIEWS
  que cambie un archivo del plugin `aiews-continuity` (0.9.500 lo hace; 0.9.300 renombró los hooks).
- **Solo se ejercitó Windows 11.** Las sesiones de agentes en macOS y Linux no.
- Los detalles de Orca se verificaron en Orca 1.4.265 y pueden cambiar con él. No se prometen resultados correctos,
  autonomía total ni ahorros medidos: los agentes todavía pueden equivocarse; AIE-WS hace que su trabajo sea acotado,
  visible y verificable.

## Dentro del repositorio

[Orchestration](skills/aiews-orchestration/SKILL.md) · [Worker Core](worker/aiews-worker.md) · [Skills](skills/) · [Orca](deployment/orca/README.md) ·
[Project Persistence y Agent Memory](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) ·
[Distribuciones](distribution/README.md) · [Runbook de instalación](INSTALL.md) · [Notas de release](distribution/RELEASE-0.9.500.md)

## Créditos y licencia

- AIE-WS: [Licencia MIT](LICENSE). Hasta 0.9.203 el repositorio y el plugin se llamaban
  `ai-work-system`; 0.9.300 los renombra (ver las [notas de release](distribution/RELEASE-0.9.300.md)).
- Íconos de banderas: [lipis/flag-icons](https://github.com/lipis/flag-icons), [Licencia MIT](docs/flags/LICENSE).
- Project Persistence adapta ideas de [Planning with Files](https://github.com/OthmanAdi/planning-with-files) (MIT); ver [deployment/continuity](deployment/continuity/README.md#provenance).
- Agent Memory se inspiró en [Engram](https://github.com/Gentleman-Programming/engram) (MIT), memoria persistente para agentes de código con SQLite + FTS5. Es solo inspiración: AIEWS no depende de Engram ni contiene su código.
