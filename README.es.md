<a href="README.md"><img src="docs/flags/gb.svg" width="24" alt="English"></a> [English](README.md) ·
<a href="README.es.md"><img src="docs/flags/py.svg" width="24" alt="Español"></a> Español

# AIWS (AI Work System)

Buenas prácticas en formatos estándar, más controles que hacen cumplir algunas.
Formatos: un archivo de instrucciones al estilo `AGENTS.md`, el formato Agent Skills, hooks.
Funciona con Claude Code, Codex y Antigravity.
[Orca](https://github.com/stablyai/orca) es una integración opcional (`integrations/orca/`).

Versión 0.10.1. Licencia MIT.

## Qué hace

- **Archivo de instrucciones.** Un archivo corto, instalado como el `AGENTS.md` / `CLAUDE.md` global de cada agente: `worker/aiws-worker.md`.
- **Guard.** Niega cuatro tipos de comando de shell antes de que corran: listar el entorno, desactivar un sandbox, saltar los hooks de Git, seleccionar procesos por nombre. Es una heurística, no un sandbox: `deployment/continuity/aiws-continuity/hooks/aiws_guard.py`.
- **Agent Memory.** Un almacén local compartido por los tres agentes: `.../hooks/aiws_memory.py`.
- **Continuidad del proyecto.** Al iniciar sesión el agente recibe el plan activo de `project/plans/`; al terminar el turno se le avisa si plan y contexto no coinciden: `.../hooks/aiws_continuity.py`, `tools/check_plans.py`.
- **Evidence loop.** Vuelve a correr los tests de confianza y los controles de regresión registrados, en un proceso aparte: `deployment/evidence-loop/`.
- **Report check.** Compara lo que declara un reporte (archivos, commits, pull request) con Git y GitHub: `.../hooks/aiws_report.py`.
- **Instalador.** Hace backup de lo que cambia y tiene rollback: `deployment/setup/aiws_setup.py`.
- **CI.** `python -B tools/check_all.py` corre los controles del repositorio; `.github/workflows/aiws-checks.yml` los corre en cada pull request.

Los ocho skills de dominio (desarrollo, infraestructura, seguridad, datos, presentaciones) están en el repositorio aparte [icaceresc/aiws-skills](https://github.com/icaceresc/aiws-skills).

## Instalar y desinstalar

Necesita Git, Python 3.9+ y uno de los tres agentes, con sesión iniciada.

```text
git clone https://github.com/icaceresc/aiws.git
cd aiws
python -B deployment/setup/aiws_setup.py plan
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiws_setup.py install --orca-bot none
```

`plan` no cambia nada. O abrí un agente en el clon y decile "Install AIWS".
En Codex, después confiá en los hooks con `/hooks`.
Desinstalar: `python -B deployment/setup/aiws_setup.py rollback`
(una llamada por cada paso de la instalación, del más nuevo al más viejo; `install` las imprime).
Detalles: [INSTALL.md](INSTALL.md) (en inglés).

## Mediciones

Del mantenedor, una PC con Windows, un usuario, 2026-12.
Los datos crudos no están en este repositorio.

- **Guard:** 7 denegaciones en 690 inicios de sesión (2026-11-28 a 2026-12-07): 4 `environment-exposure`, 2 `sandbox-disable`, 1 `hook-bypass`. No se clasificaron como verdaderos o falsos positivos.
- **Prueba de velocidad, Codex** (0.10.1; Codex CLI 0.177.4, gpt-6-luna, esfuerzo medio): 3 tareas chicas, 12 corridas, todas pasaron. Mediana 47,9 s con AIWS, 45,2 s sin AIWS (+6 % de tiempo, +16 % de tokens). Por tarea: arreglo de código +33 % de tiempo, edición de documentación +21 %, pregunta de datos −14 % (con mucho ruido). Sin AIWS fue más rápido en 5 de 6 pares; prueba de signos p cerca de 0,22, no significativa. En el grupo sin AIWS los plugins y hooks se desactivaron solo para ese proceso, así que mide solo eso. Detalle: [release v0.10.1](https://github.com/icaceresc/aiws/releases/tag/v0.10.1) (en inglés).
- **Latencia de hooks** (sintética, 15 corridas por modo, proceso Python nuevo): SessionStart 165-185 ms, Stop 210-236 ms, guard 68-72 ms por llamada a herramienta.
- **Archivo de instrucciones:** 52 líneas, 6.883 bytes, unos 1.700 tokens (bytes / 4, `tools/measure_overhead.py`), al 2026-12-11.
- **CI:** 1 corrida fallida en 26 terminadas. El fallo fue correcto: 20 links rotos.

## Límites

- Probado por un solo usuario, solo en Windows.
- Lo entregado no se mide: no hay métricas de resultados.
- Los modelos no se vuelven deterministas. El guard y los controles hacen cumplir unas pocas reglas; el resto es consejo.
- La prueba de velocidad es chica (3 tareas chicas, solo Codex) y no concluyente; no midió una misión completa.
- La integración con Orca es opcional y solo la probó su autor.
- Agent Memory depende de que el modelo guarde y use las memorias.

## Más

[INSTALL.md](INSTALL.md) · [Hooks, memoria, guard](deployment/continuity/README.md) · [Evidence loop](deployment/evidence-loop/README.md) · [Orca](integrations/README.md) · [Changelog](CHANGELOG.md)
