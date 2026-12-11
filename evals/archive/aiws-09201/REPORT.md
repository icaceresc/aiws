# JP-AIWS-09201-IMPLEMENT — Project Persistence Automation

**Candidata 0.9.201, NO aprobada.** Rama `candidate/aiws-09201` (worktree Orca `aiws-09201`), base `main` `20ae76d`. Sin merge, push, tag, release, actualización de plugins ni instalación global.

## Resultado

Se añade un plugin **opcional y separado**, `aiws-continuity`, para Claude Code y Codex. Cuando una sesión inicia, se reanuda, se limpia o se compacta, su hook `SessionStart` lee `project/context.md` → `active_plan` → plan, y entrega al agente un resumen acotado:
- plan y SHA256;
- `status` y `commits`;
- pasos hechos y abiertos, y el siguiente paso;
- el texto del plan, marcado como dato.

Sin plan activo, el hook es silencioso. No escribe nada, falla en abierto y nunca aprueba, cierra ni edita planes.

**Beneficio demostrado** en el caso de olvido: sin el hook, Claude y Codex respondieron UNKNOWN; con el hook, ambos recuperaron misión, paso hecho, siguiente paso y el código de aceptación `ORCHID-731`, sin abrir archivos.

## Antes / después

| | AIWS 0.9.2 | Candidata 0.9.201 |
|---|---|---|
| Nueva sesión con misión activa | El agente debe decidir leer `project/context.md` y el plan (Worker §7) | El plan llega al contexto antes del primer mensaje (Claude, Codex) |
| Sin plan | Nada | Nada (salida de 0 bytes, verificada) |
| Fuente de verdad | `project/` + Git | Igual. El hook solo lee y advierte «verifica antes de actuar» |
| Antigravity / OpenCode | Instrucciones | Sin cambio (no se simulan hooks) |
| Instalación | Motor de setup y plugin principal | Igual. El plugin de continuidad se activa aparte, y se pausa o desinstala con los CLIs oficiales |

## Archivos

- **Añadidos:**
  - `deployment/continuity/`: el plugin, con `hooks/aiws_continuity.py`, `hooks/hooks.json`, `hooks/codex-hooks.json` y dos `plugin.json`;
  - dos marketplaces;
  - `README.md`, `test_aiws_continuity.py`, `upstream.json` y `compare_upstream.py`;
  - `evals/archive/aiws-09201/` (este informe, evidencia y fixture);
  - `project/plans/archive/jp-aiws-09201-implement.md`.
- **Modificados:** `INSTALL.md` (sección breve), `.github/workflows/aiws-checks.yml` (una línea, la nueva suite) y `project/context.md` (`active_plan`).
- **Sin cambios:** Worker Core, Skills, motor `deployment/setup/` y paquetes. Los cuatro ZIP de distribución tienen hashes idénticos a `main`.

## Pruebas

1. **Deterministas:** 23 OK en Python 3.9.13 y 3.13. Dos se omiten en Windows porque crear symlinks de archivo requiere privilegio; en CI Linux corren. Cubren:
   - silencio (sin repo, contexto, línea o con `none`) e interruptor `AIWS_CONTINUITY=off`;
   - inyección desde subdirectorios, formas de puntero y payload inválido;
   - límite en unidades UTF-16 (incluido Unicode suplementario) con truncado declarado, y marco con nonce no falsificable;
   - avisos sin filtrar contenido ajeno ante:
     - puntero duplicado;
     - formas no documentadas (`../`, absoluta, unidad, UNC, dispositivo), rechazadas antes de tocar el sistema de archivos;
     - `project/`, `project/plans/` o plan enlazados o con junction, rechazados con `lstat` sin seguirlos; una prueba espía lo demuestra en los cuatro componentes;
     - alias dentro de `project/plans/`;
     - HTML ambiguo;
     - archivos de más de 256 KiB;
     - plan cerrado, sin pasos abiertos o inválido;
   - puntero dentro de bloque de código ignorado;
   - una instantánea que prueba que no se escribe nada;
   - paridad de parseo con `evals/four-pillars/check_fixtures.py`, incluidos casos HTML;
   - manifiestos, incluido el comando Windows decodificado;
   - fuente sin red ni subprocesos.
2. **Reales** (sesiones nuevas; resúmenes en `evidence/`):

| Caso | Línea base | Candidata |
|---|---|---|
| Claude, sin herramientas (olvido) | UNKNOWN | 4/4 campos + `ORCHID-731`; hook exit 0, 1318 bytes (repetido tras la revisión: igual) |
| Claude, sin plan | — | hook 0 bytes; respuesta UNKNOWN (sin cambio de comportamiento) |
| Claude, herramientas de lectura, «¿en qué estábamos?» | 5 tool calls, 6 turnos, US$0.116, 34 s; detectó que el plan dice «commit 1» pero solo existe el commit semilla | 0 tool calls, 1 turno, US$0.057, 5 s; respuesta correcta, pero **sin verificar Git** (no vio esa discrepancia) |
| Codex, sin comandos (olvido) | UNKNOWN | 4/4 campos + `ORCHID-731`, 0 comandos (repetido con el script final `f184e51`: igual, sin cambio en `config.toml`) |
| Instalación/desinstalación oficial (homes aislados) | — | Claude y Codex PASS; los hashes de la configuración real no cambiaron |

3. **Regresión:** la batería equivalente a CI (`evidence/ci-*.txt`) da en la candidata el mismo resultado que en `main`, más la suite nueva. Los cuatro ZIP de distribución son idénticos byte a byte. Con Python 3.13, la versión de CI, setup (67, 1 skip) y continuity scorers (45) pasan en ambos lados. Con el Python 3.9.13 local hay diferencias que no vienen de la candidata:
   - `test_continuity_scorers` falla también en `main`: usa `tarfile.extractall(filter=)`, que este Python no tiene.
   - Hubo un fallo intermitente de `test_aiws_setup` que no se reprodujo.
   - Los builders de OpenCode/Antigravity se niegan a sobrescribir la salida de una corrida previa. Con `dist/` regenerado por mí, pasan con hashes idénticos.

**Correcciones** (máximo dos por ruta):
- **Claude 1:** de forma shell a forma *exec* (`python -B …`). Sin Git Bash, Claude corrió el hook en PowerShell 5.1, que no acepta `||`.
- **Codex 1:** `$ProgressPreference='SilentlyContinue'`. PowerShell anteponía CLIXML de progreso al JSON.
- **Codex 2:** sandbox `workspace-write`. Con `read-only`, Codex no cargó los hooks del proyecto; lo comprobé con una sonda.

**Aviso Stop (B): excluido.** Se disparó correctamente sin bloquear, pero repitió lo que el informe final del Worker ya decía y aparecería al final de cada turno.

## Qué sigue dependiendo del agente

- Verificar el plan contra Git antes de actuar o informar. En la prueba con herramientas, la candidata respondió desde el resumen sin verificar.
- Escribir y cerrar plan y contexto (Worker §7).
- Que el modelo use el contexto inyectado.
- En Antigravity, toda la continuidad.

## Mantenimiento, desactivación y reversión

- **Costo:** un script stdlib de 245 líneas y dos manifiestos que deben seguir los formatos de hooks de Claude y Codex. `compare_upstream.py` compara 8 archivos vigilados de PWF contra el commit fijado `2362ca3`, sin actualizar nada.
- **Pausar:** `AIWS_CONTINUITY=off` o `claude plugin disable`.
- **Quitar:** `claude plugin uninstall …` / `codex plugin remove …` y quitar el marketplace (comandos en `deployment/continuity/README.md`).
- **Revertir la candidata:** no integrar la rama.

## Routing

- **Ejecutor:** Claude Code (Opus 5.5) en Orca. Análisis, implementación y pruebas los hice directamente, porque eran tareas acotadas.
- **Sujetos de prueba:** Claude `sonnet`/low (efectivo `claude-sonnet-5-5`) y Codex con su modelo por defecto/low (modelo efectivo UNKNOWN).
- **Revisión independiente:** Worker Orca Codex `gpt-6.1-sol`/high, solo lectura (run `run_7976157f61db`, dispatch `ctx_e632ea1a32c9`). Resultado más abajo.
- **Costos:** solo los de Claude están medidos. Los de Codex y las cuotas son UNKNOWN.

## Incidente: confianza persistida en `~/.codex/config.toml`

- **Hecho verificado:** `codex exec` en modo `workspace-write`, con o sin `--approve-for-me`, añade `[projects.'<dir>'] trust_level = "trusted"` para el directorio de trabajo.
- Mis corridas añadieron tres entradas, todas a directorios sintéticos desechables bajo `scratch/` ignorado:
  - `…\pwf-09201\scratch\pwf-09201-e559b16e\proj\codex-a` y `…\codex-b` (JP-09201, 2026-11-17 16:28);
  - `…\aiws-09201\scratch\jp09201impl\real\codex-probe` (esta misión).
- Una cuarta entrada, `C:\Users\<user>\orca\workspaces\ai_work_system\aiws-09201` (17:36), la creó el lanzamiento del Worker revisor Codex de Orca en ese worktree. Es el comportamiento habitual del lanzamiento, y ya existe una entrada equivalente de una misión anterior (`aiws-080-audit`).
- El informe de JP-09201 afirmó erróneamente que no se había tocado configuración global. Este registro lo corrige.
- No eliminé las entradas porque escribir en la configuración global requiere autorización del Human.
- Mitigación aplicada después: la prueba candidata de Codex se ejecutó en el directorio ya confiable, y el hash de `config.toml` no cambió.
- **Remedio propuesto** (decisión del Human): borrar exactamente las tres secciones de dos líneas de los directorios sintéticos. La cuarta conviene conservarla mientras exista el worktree.
- **UNKNOWN:** si Orca u otras herramientas dependen de ellas. No se espera, porque los directorios son desechables.

Otros efectos nativos esperables de usar los agentes: transcripts de sesión en las carpetas propias de Claude y Codex.

## Límites

- Compactación real no probada: el matcher `compact` está registrado según la documentación, pero el comportamiento real es UNKNOWN.
- Codex probado con hooks de proyecto que usan el mismo JSON del plugin y `PLUGIN_ROOT` simulado. Una sesión real con el plugin Codex instalado no se probó, porque exigiría instalación global; solo se probó la instalación aislada.
- macOS y Linux no probados.
- Una sola prueba por caso, sin estadística.
- La `/hooks` trust de Codex fue omitida por invocación (`--dangerously-bypass-hook-trust`) solo en las pruebas. En uso real la revisión `/hooks` es obligatoria.

## Revisión independiente

Worker Orca Codex `gpt-6.1-sol`/high, solo lectura, sin ejecutar CLIs de agentes, sin red y sin leer configuración del home. Run `run_7976157f61db`.

1. `ctx_e632ea1a32c9` sobre `7472e48`: **CHANGES REQUESTED**, cuatro *major*:
   - links o junctions podían redirigir lecturas;
   - un puntero UNC se resolvía antes de rechazarlo;
   - faltaba la regla de HTML ambiguo del verificador de referencia;
   - el truncado silencioso a 256 KiB permitía aceptar estado parcial.
   Corregidos en `4e5494e`.
2. `ctx_4ad8fdd0e913` sobre `4e5494e`: **CHANGES REQUESTED**, un *major*: las guardas de links seguían el link (`is_file`/`resolve`) antes de rechazarlo, y aceptaban alias dentro de `project/plans/`. Corregido en `f184e51` con `os.lstat` (symlink o reparse point) por componente y sin `resolve()`. La prueba espía nueva falla contra `4e5494e`.
3. `ctx_903d8d23eabd` sobre `f184e51`: **APPROVE**, sin hallazgos pendientes ni nuevos.

El revisor marcó como UNKNOWN la validación de la documentación oficial y de la procedencia upstream, porque se le prohibió el acceso a red y a fuentes externas. Ambas quedaron verificadas por el ejecutor: documentación oficial en la fase 1 y manifiesto de integridad PWF de JP-01.
