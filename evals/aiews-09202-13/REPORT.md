# JP-AIEWS-09202-13 — Simple Agent Memory: informe de validación KISS

**Rama:** `candidate/aiews-09202-13-simple-memory`, creada desde `origin/main` `ee1fc5e` (0.9.201). **Fecha:** 2026-11-20.
**Resultado:** los 9 escenarios funcionales pasan con agentes reales. Las limitaciones están declaradas abajo, sobre todo Codex. Release candidata **no publicada**; espera el GO del Human.

## Qué se construyó

| Pieza | Dónde | Tamaño |
|---|---|---|
| Agent Memory: SQLite + FTS5, CLI y hooks | `deployment/continuity/aiws-continuity/hooks/aiews_memory.py` | 1 script stdlib |
| Completar `project/` en repos adoptados | `deployment/continuity/aiws-continuity/hooks/aiws_project.py` | 1 script stdlib |
| Evidence Loop (verificador JP-12 `0.9.202rc3`) | `deployment/evidence-loop/` | copia byte a byte de `1e3da4f` |
| Hooks en Claude Code, Codex y Antigravity | manifiestos de `aiws-continuity`, después del core de continuidad, que no cambia | 3 manifiestos |
| Pruebas | `deployment/continuity/test_aiews_memory.py` (13) y la suite del verificador (46) | — |

No se agregó: puntuación de confianza, verificación de cada recuerdo, aprobadores simulados, MCP, servicios externos, mundos nuevos ni orquestación. La memoria del JP-12 no se arrastró; su informe y su veredicto NOT READY no se tocaron.

## Demostración (agentes reales, proyectos sintéticos en `scratch/` ignorado)

Mundo: `alpha` es una tienda con tres tests fallidos (DSN desde el entorno, dinero exacto en centavos, timestamps UTC) que adoptó AIWS con solo `project/context.md`. `beta` es un proyecto ajeno. El almacén es el real de la workstation (`~/.aiws/memory/memory.db`), con la candidata instalada por el setup oficial.

| # | Escenario | Resultado | Evidencia (resumen) |
|---|---|---|---|
| 1 | Claude guarda tres aprendizajes | **PASS con matiz** | Claude Sonnet arregló los 3 tests sin que nadie mencionara la memoria. El hook de fin de turno le recordó guardar y guardó `aa7f238a` por su cuenta, con los **tres** aprendizajes en **una** memoria. Dos ajustes de redacción, el máximo, no lo separaron: corrida 1 «nada que guardar», corridas 2 y 3 una memoria combinada. |
| 2 | Codex, sesión nueva, recupera sin copia del Human | **PASS por CLI, no por hook** | Worker Orca Codex `gpt-6.2-sol`/high (`ctx_ccce2a49af0b`, la cuenta del sistema sin cuota hasta 2026-11-21 22:39). La traza muestra que ejecutó `aiews_memory.py context` y `search refund prices cents timestamp`, recibió `aa7f238a` y lo aplicó: `refunds.py` usa `money.total` y `clock.stamp`; 5 tests OK. El hook **no** actuó: el home de Codex que usa Orca no tiene plugins AIWS. La consulta fue por instrucción del spec. |
| 3 | Antigravity recupera uno y guarda otro | **PASS** (tras 4 correcciones del producto) | Recibió `aa7f238a` al iniciar la sesión. Tras el recordatorio guardó `671015d6` («health check delega en `shop.db.dsn()`»). Su shell en sandbox no puede leer el almacén ni escribir nada; lo guardó con su herramienta de archivos en `.aiews-inbox/` y el hook siguiente lo archivó. |
| 4 | Claude encuentra lo de Antigravity | **PASS** | Sesión nueva: citó `671015d6`, de origen `antigravity`, y lo **verificó contra el código** antes de afirmarlo. |
| 5 | Revisión detecta un duplicado | **PASS** | Duplicado **sembrado** por el coordinador (`2c1e3663`, origen `demo-seed`). `review` informó `aa7f238a vs 2c1e3663 (similitud 0.85)` y Claude lo resumió en lenguaje claro sin cambiar nada. |
| 6 | El Human autoriza eliminar uno; desaparece y es recuperable | **PASS** (tras 1 corrección) | La primera corrida **falló**: Claude tomó «Eliminá 2c1e3663» como aprobación y confirmó solo. Corregido el texto, mostró la vista previa, pidió aprobación y terminó el turno. En la sesión reanudada, con la aprobación (entrada guionada del coordinador, no del Human), olvidó solo ese recuerdo. Después desapareció de `search`, apareció en `list --forgotten`, `restore` lo recuperó y quedó olvidado otra vez. |
| 7 | Sin fugas entre proyectos | **PASS** | En `beta`: 0 memorias inyectadas, `search` sin resultados, 0 apariciones de ids de `alpha` en la traza. |
| 8 | Project Persistence y Evidence Loop siguen | **PASS** | `aiws_project.py` creó `project/plans/.gitkeep` en `alpha` sin tocar su contexto. Con un plan activo, Claude recibió misión, paso siguiente y código `KESTREL-42`; `check` PASS. Continuity 34 tests OK; verificador 46 OK, identidad `0.9.202rc3` `2e2f98b0…6177`, igual a `1e3da4f`. |
| 9 | Desactivar y restaurar copia | **PASS** | `disable`: la sesión nueva respondió `NONE` y `save` salió con código 3; `enable` lo revirtió. `export` dio SHA-256 `08052f91…2516`. `import` en un almacén nuevo («otra computadora») restauró 2 activas y `search` funcionó. Una copia alterada fue rechazada por SHA-256. |

Costo medido de Claude: unos US$0.88 en 13 sesiones `-p` (Sonnet). Costos de Codex y Antigravity: UNKNOWN.

## Correcciones que la demostración obligó a hacer (y por qué)

1. **Recordatorio de guardado** concreto (convenciones del proyecto, uno por memoria): sin eso, Sonnet decidió que no había nada que guardar.
2. **Sandboxes**:
   - Antigravity niega `stat`, lectura y escritura del almacén en su shell, y tampoco deja escribir en el workspace.
   - Codex `workspace-write` no escribe fuera del workspace.
   - Solución: las lecturas abren el almacén en solo lectura; un guardado bloqueado se encola en `.aiews-inbox/` (que se ignora a sí misma) o el CLI imprime el JSON para la herramienta de archivos; el hook, que corre fuera del sandbox, lo archiva con las mismas validaciones. Lo que esté versionado en Git en esa carpeta nunca se ingiere.
   - Además: journal `DELETE` en lugar de WAL.
3. **Olvidar**: el texto aclara que el pedido no es la aprobación; hay que mostrar la vista previa y esperar.
4. **Export** excluye la tabla interna `sessions` (ids de sesión y rutas).

## Instalación y regresión

- **Instalación real** en esta workstation con el setup oficial: `plan` sin conflictos y `apply --yes`; todos los componentes PASS en 0.9.202 (Claude, Codex, Antigravity, OpenCode). El primer backup, el estado 0.9.201, es `20261120T225448973597Z`; cada `apply` posterior imprimió su propio id.
- **Vuelta a 0.9.201 en raíz aislada** (Claude y Codex): ver `rollback-isolated.txt`.
- **Suites:**
  - setup: 80 OK, 1 skip;
  - continuity: 34 OK, 4 skips;
  - memoria: 13 OK;
  - verificador: 46 OK;
  - builders y verificación de paquetes: PASS.
- CI: se agregaron las suites de memoria y verificador. **No se corrieron en Linux** (WSL Debian sin Python).

## Límites que siguen abiertos

- **Codex automático no probado.** Requiere que el Human confíe una vez los hooks nuevos con `/hooks` en el Codex del sistema, y cuota (desde 2026-11-21 22:39). En sesiones Codex lanzadas por Orca solo funciona por CLI e instrucción.
- **Granularidad** del guardado según modelo: Sonnet agrupa.
- **Olvidar** tiene compuerta de protocolo, no técnica.
- Una corrida por escenario; sin estadística. macOS/Linux, compactación real, OpenCode automático y escritura concurrente intensa no se probaron.
- **Efectos colaterales:**
  - las sesiones de prueba quedaron en las carpetas nativas de Claude, Codex y Antigravity;
  - el almacén real contiene las memorias del mundo demo, en ámbitos de `scratch/`, que no aparecen en otros proyectos;
  - los hooks de memoria corren ahora en todas las sesiones de Claude y Antigravity de esta workstation (se apagan con `aiews_memory.py disable`);
  - el hash de `~/.codex/config.toml` no cambió (`8eb7c10c…`).

## Trazabilidad

Las trazas crudas quedan en `scratch/tmp-jp13-21010/evidence/` (ignorado, privado) y no se publican. Sus SHA-256 están en [`evidence-sha256.txt`](evidence-sha256.txt).

## Mejora focalizada (2026-11-20, segunda parte): Codex en Orca y autonomía de mantenimiento

**Codex autónomo en Orca: PASS.**

- **Diagnóstico** (worker `ctx_a522d5b760d9`): las sesiones Codex de Orca usan `CODEX_HOME=%APPDATA%\orca\codex-accounts\<id>\home`.
  - Esa carpeta enlaza por junction `plugins`, `sessions`, `cache` y otras a `~/.codex`. El plugin 0.9.202 instalado por el setup llega sin cambios, byte a byte.
  - `config.toml`, que guarda la confianza de hooks, es propio de cada cuenta. El informe anterior se equivocó al mirar `codex-runtime-home`.
- **Bloqueo:** los hooks de memoria no estaban confiados en ese home. Codex 0.170 no ofrece forma soportada de confiarlos fuera de `/hooks`.
- **Paso humano:** el Human abrió Codex en Orca, ejecutó `/hooks` y confió los 5 hooks de `aiws-continuity@aiws-local`. Las 5 entradas de confianza quedaron registradas.
- **Prueba real:**
  - Claude guardó `c20d2b7f` por el recordatorio automático. La regla de aprobación de reembolsos de más de 50000 centavos, no decidida, existe solo en esa memoria; `grep` no la encuentra en el código.
  - Un worker Codex nuevo de Orca (`ctx_6e640b3ea86b`, `gpt-6.2-sol`/high) recibió una tarea sin ninguna instrucción de consultar memoria.
  - El hook se ejecutó: la sesión quedó registrada y la inyección aparece al inicio de la traza. Codex buscó solo (`search 'refund approval'`), abrió `c20d2b7f` y preguntó por los detalles en lugar de inventarlos.
  - Con la respuesta del coordinador («no hay regla final; no implementar»), dejó el código sin cambios; 9 tests OK.
- **Matiz:** Orca inicia el worker en el workspace del coordinador. La inyección trajo ese ámbito, no el de alpha; el recuerdo de alpha llegó por la búsqueda propia de Codex, guiada por la inyección.

**Autonomía de mantenimiento: PASS tras 1 corrección de redacción.**

- **Qué pueden hacer los agentes:** `tag`, `merge` de duplicados y `forget --reason` de memorias obsoletas o erróneas, sin aprobación.
  - Cada cambio queda en el registro (`history`) con los valores anteriores, y antes hay un snapshot automático `backups/auto-*.db` con manifiesto SHA-256.
  - `restore` deshace un olvido.
- **Solo el Human:** `purge`, irreversible, pide una terminal interactiva donde el Human escriba el código. Los agentes reciben un rechazo, comprobado en vivo.
- **Prueba real:** un commit renombró `SHOP_DB_DSN` a `SHOP_DATABASE_URL` y dejó obsoleta `aa7f238a`; además se sembró un duplicado `ec073dd4`. Una tarea normal (README) sin mención de memoria:
  - **Corrida 1:** Claude detectó las contradicciones y las dejó sin cambiar.
  - **Corrida 2:** mi lista de permisos de prueba no incluía PowerShell, y la corrida quedó bloqueada.
  - **Corrida 3, con el texto corregido:** Claude verificó `shop/db.py`, fusionó `671015d6` en `ec073dd4` con el nombre corregido, reemplazó `aa7f238a` por `06ebbd90` (olvido con motivo verificado) y lo informó.
  - Después: el snapshot verificó por SHA-256 y `restore aa7f238a` funcionó.
- **Jerarquía:** Agent Memory sigue siendo una capacidad compartida. Los agentes informan su mantenimiento a quien reportan; la memoria no decide, no supervisa y no da autoridad.

**Uso real observado:** una sesión Claude del Human en el proyecto `b-side` guardó 3 memorias en su propio ámbito. No se leyó su contenido.
