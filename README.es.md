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
    <img src="docs/hero-light.svg" alt="AIEWS 0.9.300, el primer producto de AIE: Human, Orchestrator y Workers, con Project Persistence, Agent Memory y Evidence Loop en todos ellos" width="100%">
  </picture>
</p>

# AIEWS — The AIE Work System

**Human Driven · AI Powered · Evidence Verified**

AIEWS es el primer producto de AIE (AIE = Analytics, Intelligence and Engineering): el sistema de
trabajo con IA que produce resultados confiables y verificables. Es una forma de trabajar con
agentes de IA, independiente del proveedor. Vos definís el objetivo y conservás las decisiones;
un agente orquestador convierte ese objetivo en trabajo acotado; los agentes ejecutores (Claude
Code, Codex, Antigravity, OpenCode) lo realizan y devuelven evidencia. Se instala en los agentes
que ya usás: instrucciones, Skills y unos pocos hooks pequeños. No es una aplicación ni un
servicio nuevo.

## Cómo funciona

```text
Human ──objetivo, límites, decisiones──▶ Orchestrator ──Job Packets acotados──▶ Workers
  ▲                                                                              │
  └────────────── resultados con evidencia: tests, diffs, informes ◀─────────────┘
```

En Orca, el lado del Orchestrator tiene dos roles: un **Strategic Companion** (un bot de Orca)
madura tus ideas y escribe el Job Packet, y un **Project Orchestrator** por misión la ejecuta
(ver [En casa en Orca](#en-casa-en-orca)).

Tres capacidades acompañan cada sesión y cada agente (el **Software Garden**):

| | Qué hace por vos |
|---|---|
| **Project Persistence** | Cada repositorio guarda su contexto y su plan activo en `project/`. Una sesión nueva, de cualquier agente, empieza sabiendo qué se decidió y qué sigue. |
| **Agent Memory** *(experimental)* | Un almacén SQLite local por computadora. Los agentes recuerdan los aprendizajes del proyecto al empezar una sesión, guardan los nuevos al terminar trabajo real y lo mantienen ordenado: fusionan duplicados y corrigen u olvidan lo obsoleto. Todo queda registrado y es reversible; solo vos podés borrar de forma permanente. |
| **Evidence Loop** | Un verificador que ejecuta los tests de confianza en un proceso aparte y rechaza un cambio que reintroduce un defecto registrado, aunque el agente haya editado los tests. |

Debajo están los dos fundamentos: **Orchestration** (planificar, elegir el agente, modelo y
esfuerzo adecuados, verificar) y **Worker Core** (inspeccionar, implementar, comprobar,
informar), más diez Skills especializadas en desarrollo, infraestructura, seguridad, datos y
presentaciones.

## Agentes soportados

Lo que se vio funcionando en sesiones reales de 0.9.202 (0.9.300 mantiene las capacidades y renombra los plugins):

| Agente | Worker Core y Skills | Project Persistence | Agent Memory |
|---|---|---|---|
| Claude Code | Sí | Automática | Automática |
| Codex (también cuentas gestionadas por Orca) | Sí | Automática después de confiar los hooks una vez con `/hooks` | Automática después de `/hooks` |
| Antigravity | Sí | Automática | Automática (por su sandbox, los guardados pasan por una pequeña cola) |
| OpenCode | Sí | Automática (los avisos de fin de turno llegan en el turno siguiente) | Solo por línea de comandos |

## En casa en Orca

[Orca](https://github.com/stablyai/orca) es el hogar oficial y el canal principal de AIEWS. Orca
lanza los CLI de los agentes y cada uno carga los plugins de AIEWS y el Worker Core que dejó el
instalador, así que todo bot, orquestador y worker de Orca recibe AIEWS sin código específico de
Orca. El Core sigue siendo portable: funciona igual sin Orca.

```text
Human (CEO: decide y es responsable)
  └─ Strategic Companion (un bot de Orca que configurás vos; se adopta con un bloque corto de SOUL)
       └─ Project Orchestrator (un worker de Orca por misión)
            └─ Workers (Claude Code, Codex, Antigravity, OpenCode)
```

El Companion escribe el Job Packet, pone cada decisión en un ítem con botones Needs-you, delega un
Orchestrator por misión después de tu GO, responde sus consultas de gate y revisa sus informes
contra la evidencia. Nunca ejecuta el trabajo. Una tabla de **Smart Routing** (heurística
mantenida) sugiere agente, modelo, esfuerzo y sesión para cada tipo de tarea. Guía:
[deployment/orca](deployment/orca/README.md) · [perfil del Companion](deployment/orca/companion/README.md) ·
[Smart Routing](deployment/orca/smart-routing.md).

## Inicio rápido

Necesitás Git, Python 3.9 o superior (3.13 para el Evidence Loop) y al menos uno de los agentes
de arriba con la sesión iniciada. El repositorio es privado: necesitás acceso.

```text
git clone --branch v0.9.300 https://github.com/icaceresc/aie-ws.git
cd aie-ws
python -B deployment/setup/aiews_setup.py plan
python -B deployment/setup/aiews_setup.py apply --yes
python -B deployment/setup/aiews_setup.py verify
```

`plan` no cambia nada y muestra qué instalaría en cada agente. `apply` hace un backup primero e
imprime un id de rollback. Después abrí sesiones nuevas de tus agentes. En Codex, escribí
`/hooks` una vez y confiá los hooks de `aiews-continuity`, en cada home de Codex que uses. Si actualizás desde 0.9.203 con Codex: después de confiar, ejecutá `apply --agents codex --yes` otra vez para retirar el plugin 0.9.203 (con Orca hay dos homes de Codex; INSTALL.md tiene el orden). También podés pedírselo a tu agente:
*«Instalá AIEWS siguiendo INSTALL.md»*. Detalles: [INSTALL.md](INSTALL.md).

Para adoptar un repositorio: `python -B deployment/setup/aiews_setup.py init --repo <ruta>`.

## Cómo se ve un día de trabajo

1. Le decís a Claude Code: *«Hacé pasar los tests. No hagas commit.»*
2. Lee el plan activo de `project/` y las memorias del proyecto, corrige el código, corre los tests e informa.
3. Antes de terminar, guarda lo que la próxima sesión tendría que redescubrir:
   `[aa7f238a] Convenciones de la tienda: el DSN viene de SHOP_DB_DSN, dinero en centavos Decimal, timestamps UTC`.
4. Al día siguiente, una sesión de Codex en Orca recibe una tarea de reembolsos. Encuentra esa memoria
   y una regla de negocio pendiente que registró otro agente, y te pregunta en vez de inventar los detalles que faltan.
5. Después de que alguien renombra `SHOP_DB_DSN`, el siguiente agente nota que la memoria ya no coincide
   con el código. La reemplaza, fusiona un duplicado y lo cuenta en su informe.
6. Si un cambio posterior reintroduce un defecto registrado, el Evidence Loop lo rechaza, aunque también se hayan editado los tests.

Los pasos 1 a 5 vienen de sesiones reales de la validación de 0.9.202 ([informe](evals/aiews-09202-13/REPORT.md)); el paso 6
lo comprueban la suite del verificador y un control de la release.

## Cómo trabajamos

> **Make it exist. Make it work. Make it better.**
>
> **Rigor**, sin burocracia · **Excelencia**, sin perfección · **Autonomía**, sin irresponsabilidad

## Limitaciones

- Agent Memory es **experimental**. Que un agente guarde, cuánto divida sus aprendizajes y que use
  una memoria depende del modelo. Los agentes pueden olvidar memorias por criterio propio; queda
  registrado y es reversible, pero un olvido equivocado oculta la memoria hasta que alguien la restaure.
- Codex ejecuta los hooks solo después de confiarlos con `/hooks`, en cada home de Codex que uses,
  y otra vez cuando cambia el archivo de hooks (0.9.300 los renombró: confiálos de nuevo).
- Smart Routing es una heurística: sin optimalidad ni ahorros medidos. Los detalles de Orca se
  verificaron en Orca 1.4.265 y pueden cambiar con él.
- Las memorias nunca se sincronizan entre computadoras: se exportan e importan. Los ámbitos por
  proyecto son una convención para un usuario, no una frontera de seguridad.
- Sin promesas de resultados correctos, autonomía total ni ahorros medidos. Los agentes pueden
  equivocarse; AIEWS hace que su trabajo sea acotado, visible y verificable. Una corrida real por
  escenario de validación, sin estadística. Probado en Windows 11.

## Recuperar y volver atrás

- **Pausar Agent Memory**: `python -B ~/.aiews/channels/claude/aiews-continuity/hooks/aiews_memory.py disable` (`enable` lo revierte).
- **Deshacer un cambio de memoria**: `aiews_memory.py history`, luego `restore <id>`, o `import` de una de las
  copias automáticas en `~/.aiews/memory/backups/`.
- **Mudarse de computadora**: `aiews_memory.py export --out <archivo>` y, en la otra, `import <archivo>`.
- **Deshacer una instalación**: `python -B deployment/setup/aiews_setup.py rollback` (una vez por cada apply).
- **Volver a 0.9.203**: `python -B deployment/setup/aiews_setup.py rollback --backup <id>` por cada apply, en orden inverso, todos (el rollback del apply del home de Orca con el mismo `CODEX_HOME`) y después `verify`. Setup rechaza un rollback fuera de orden e imprime `NEXT` con el siguiente backup y su `CODEX_HOME`. Reinstalar desde un checkout de v0.9.203 **no** revierte 0.9.300: ese instalador solo gestiona `aiws-local`, así que los dos juegos de plugins seguirían activos. El almacén de 0.9.203 en `~/.aiws` queda intacto; para llevar de vuelta las memorias escritas con 0.9.300, ejecutá `aiews_memory.py export --out <archivo>` y luego `import --merge <archivo>` (nunca un `import` simple, que reemplaza el almacén). Borrar `~/.aiws` es decisión tuya.

Más en [las notas de la versión](distribution/RELEASE-0.9.300.md) y en [deployment/continuity](deployment/continuity/README.md).

## Dentro del repositorio

[Orchestration](skills/aiews-orchestration/SKILL.md) · [Worker Core](worker/aiews-worker.md) · [Skills](skills/) · [Orca](deployment/orca/README.md) ·
[Project Persistence y Agent Memory](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) ·
[Distribuciones](distribution/README.md)

## Créditos y licencia

- AIEWS: [licencia MIT](LICENSE). Hasta 0.9.203 el repositorio y el plugin se llamaban
  `ai-work-system`; 0.9.300 los renombra (ver las [notas de la versión](distribution/RELEASE-0.9.300.md)).
- Íconos de banderas: [lipis/flag-icons](https://github.com/lipis/flag-icons), [licencia MIT](docs/flags/LICENSE).
- Project Persistence adapta ideas de [Planning with Files](https://github.com/OthmanAdi/planning-with-files) (MIT); ver [deployment/continuity](deployment/continuity/README.md#provenance).
