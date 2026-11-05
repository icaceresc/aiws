# Workstation Bootstrap v1 — Windows

Procedimiento para preparar un usuario de Windows con AIWS y, opcionalmente, el [entorno de coordinación Orca](../orca/README.md).
Un único punto de entrada: `bootstrap.ps1`. Funciona desde PowerShell sin Orca instalado.
No cambia las Skills, el Worker Core canónico, permisos, modelos ni licencias.

## Inicio mínimo

1. Obtenga Git para Windows desde [su sitio oficial](https://git-scm.com/install/windows)
   y un checkout de AIWS autorizado por AIE. Puede usar una copia privada entregada por
   el equipo antes de tener Git. No inserte tokens en URLs o comandos.
2. Abra **Windows PowerShell 5.1 o PowerShell 7**, como el usuario que utilizará los
   agentes, sin elevar a administrador. Entre al checkout revisado. Use la revisión
   aprobada por el equipo; el bootstrap no clona, cambia ramas ni actualiza AIWS.
3. Elija los proveedores que ese integrante tiene autorizados. Ejemplo con Codex:

   ```powershell
   .\deployment\windows\bootstrap.ps1 -Agents Codex
   .\deployment\windows\bootstrap.ps1 -Mode Install -Agents Codex -WhatIf
   .\deployment\windows\bootstrap.ps1 -Mode Install -Agents Codex
   ```

   Para varios agentes, desde una ventana de PowerShell:

   ```powershell
   .\deployment\windows\bootstrap.ps1 -Mode Install -Agents Codex,Claude,Antigravity
   ```

4. Si desea usar Orca y falta, instale su aplicación Windows desde [la descarga oficial](https://onorca.dev/download).
   Complete el asistente y abra Orca manualmente. No se inventan flags silenciosos ni
   se reinicia un runtime existente. Agregue el checkout como proyecto desde Orca.
5. Complete los inicios de sesión de los proveedores elegidos mediante sus interfaces
   oficiales. El script no inicia login, solicita claves, lee almacenes de credenciales,
   acepta permisos de agentes ni envía prompts. No todos los proveedores son necesarios.
6. En una terminal de Orca o en PowerShell, desde el mismo checkout:

   ```powershell
   .\deployment\windows\bootstrap.ps1 -Mode Verify -Agents Codex
   ```

Los ejemplos se ejecutan **dentro de PowerShell**. Windows PowerShell no convierte
`-Agents Codex,Claude` en un array cuando se pasa a `powershell.exe -File` desde otro
proceso. En ese caso use `-Command` con una expresión PowerShell, o seleccione un solo
agente por ejecución. No cambie permanentemente ExecutionPolicy para usar el bootstrap;
si una política bloquea scripts, siga el procedimiento autorizado del equipo para
revisar/firmar/permitir el archivo. El script y los instaladores hijos no usan `Bypass`.

## Qué automatiza y qué conserva

| Componente | Comprobación / instalación | Límite o paso manual |
|---|---|---|
| Git | Detecta ejecutable y versión | Instalación inicial oficial; no cambia identidad ni configuración Git |
| Orca Desktop/CLI | Detecta PATH o ruta estándar por usuario, versión y guías incluidas; `Verify` consulta runtime | Instalador gráfico, apertura inicial y proyecto manuales |
| Codex | Instala solo si falta y fue seleccionado; instalador PowerShell oficial | Login y permisos manuales |
| Claude Code | Igual, mediante instalador nativo oficial | Login; Git Bash es opcional según la documentación actual |
| Antigravity | Usa `agy`; instalador oficial con `--skip-aliases --skip-path` | Configuración inicial y login manuales; el script encuentra la ruta por usuario sin editar PATH |
| Worker Core | Crea la copia canónica si falta; acepta LF/CRLF/BOM equivalentes sin reescribir | Una diferencia desconocida se conserva; la actualización opcional solo admite versiones anteriores verificadas, como se explica abajo |
| Plugin AIWS para Codex | Opcional, con `-CodexPlugin`; builder existente y CLI oficial de Codex | Python 3.13 solo si necesita construir; conflictos de canal/marketplace/versión quedan para revisión |
| Skills de Orca | Comprueba acceso a `orca skills get orchestration` y `orca skills get orca-cli` | Instalar descubrimiento de Skills es opcional; la guía incluida se puede consultar directamente |

`Check` es el modo predeterminado; `Check` y `Verify` no ejecutan rutas de instalación.
`Install` requiere seleccionar agentes expresamente. Nunca reinstala un ejecutable
existente, aunque su prueba de versión falle; ese caso es `UNKNOWN` y necesita revisión.
El diagnóstico llama comandos nativos de consulta: esos programas pueden realizar su
propio mantenimiento de caché. No equivale a una auditoría de todas las escrituras del SO.

El instalador oficial de cada proveedor conserva el control de sus descargas, checksums,
registro de ejecutables y política de autoactualización. Codex/Claude pueden configurar
su PATH y autoactualización como parte de una instalación nueva. Antigravity omite
modificaciones de aliases/perfiles usando los flags documentados. Los scripts se
descargan por HTTPS a un archivo temporal, se ejecutan en un proceso separado y se
elimina únicamente ese archivo temporal. Un fallo no dispara reintentos ni reinstalaciones.
No se requiere npm, Node, WinGet, WSL, PowerShell 7, GitHub CLI ni un gestor nuevo.

Se usan las rutas del usuario efectivo, nunca un nombre fijo de workstation:

- Codex: `CODEX_HOME/AGENTS.md`, o `%USERPROFILE%\.codex\AGENTS.md`.
- Claude: `CLAUDE_CONFIG_DIR/CLAUDE.md`, o `%USERPROFILE%\.claude\CLAUDE.md`.
- Antigravity: `%USERPROFILE%\.gemini\config\AGENTS.md`.

Los overrides de homes deben ser absolutos. La creación del Worker Core rechaza
directorios enlazados y no reemplaza archivos existentes durante la instalación normal. En un conflicto se informan
ruta y hashes, nunca contenido de instrucciones. Compare los archivos en un editor
local; no pegue configuraciones privadas en un agente. El bootstrap no ofrece `-Force`
ni fusión automática.

### Actualización opcional del Worker Core

`-Mode Install -Agents <agente> -UpdateCore` habilita explícitamente la sustitución
solo cuando el contenido existente coincide con una huella normalizada de una
distribución anterior oficial verificada. **En esta candidata la lista de huellas
está vacía:** ninguna versión anterior real se reconoce automáticamente y cualquier
archivo diferente permanece en `CONFLICT`; compárelo localmente y obtenga el
consentimiento del dueño para una fusión manual. La ruta de actualización fue
probada con fixtures, no con una instalación real anterior.

Si en el futuro se acredita una huella y se habilita esa ruta, el script conserva
un respaldo `<archivo>.aiws-backup`, verifica el resultado y no sobrescribe un
respaldo existente. Ante `UNKNOWN` o una interrupción, revise el destino y el
respaldo antes de reintentar; la recuperación es manual. No elimina ni modifica
Environment Adapters o configuraciones personales.

Tras una instalación nueva, abra otra terminal y compruebe que Orca encuentra el
proveedor. Encontrar el ejecutable por una ruta conocida en este script no demuestra
su descubrimiento por Orca. Si `agy` no resuelve en PATH, puede invocarlo como
`& "$env:LOCALAPPDATA\agy\bin\agy.exe"`; revise con el dueño cómo exponer esa ruta
mediante la configuración soportada de Orca. El bootstrap no modifica perfiles para
resolver ese paso ni promete que un proceso Orca ya abierto herede un PATH nuevo.

## Plugin AIWS opcional

Solo corresponde a quien usará AIWS desde Codex. No publica ni importa nada en una
cuenta ChatGPT o en un workspace remoto:

```powershell
.\deployment\windows\bootstrap.ps1 -Mode Check -Agents Codex -CodexPlugin
.\deployment\windows\bootstrap.ps1 -Mode Install -Agents Codex -CodexPlugin -WhatIf
.\deployment\windows\bootstrap.ps1 -Mode Install -Agents Codex -CodexPlugin
```

Reutiliza `tools/build_openai_plugin.py`, sin otra implementación del empaquetado.
Si el paquete local no existe, requiere el Python 3.13 adoptado por este repositorio
([instalación oficial](https://www.python.org/downloads/windows/)). Un paquete/archive/staging
preexistente que requiera regeneración queda para revisión, protegiendo marketplaces
en uso. El catálogo estándar de Codex se crea bajo `dist/openai/.agents/plugins/marketplace.json`
solo si falta; un catálogo incompatible no se sobrescribe. `dist/` sigue siendo salida
generada, no fuente canónica ni distribución publicada. No mueva/elimine el checkout
después de registrar su marketplace local.

La instalación usa únicamente:

```text
codex plugin marketplace list --json
codex plugin marketplace add <checkout>/dist/openai --json
codex plugin add ai-work-system@aiws-local --json
codex plugin list --json
```

Antes de instalar, verifica el inventario. Un plugin existente deshabilitado, desincronizado
o presente únicamente en otro canal requiere decisión del dueño; no se habilita,
reemplaza ni duplica automáticamente. Un `aiws-local` que apunta a otro checkout se
conserva. La verificación exige estado habilitado, versión canónica, campos portables
del manifiesto, membresía de archivos y hashes de las Skills/logo instalados. Solo
admite la extensión OpenAI de presentación; no atribuye identidad byte por byte a sus
colores/textos. Una CLI sin esos comandos o con JSON desconocido queda `UNKNOWN`.

Inicie una conversación nueva después de instalar. La presencia de archivos y hashes
no demuestra carga efectiva ni obediencia. Verifique la carga mediante las herramientas
de diagnóstico del agente o, con consentimiento, una tarea A0 pequeña que cite las
instrucciones y el Skill realmente cargados. Eso puede consumir cuota y no se ejecuta
automáticamente.

## Usarlo desde Orca

La terminal integrada puede ejecutar los mismos comandos PowerShell. No use
`worker-start` para el bootstrap, ni autorice instalaciones solo mediante un prompt
de un Worker. La persona revisa primero `Check` y `-WhatIf`, y luego ejecuta `Install`.
Para cargar la guía del binario efectivo:

```powershell
orca skills get orchestration
orca skills get orca-cli
```

Se respeta `ORCA_CLI_COMMAND`, luego `ORCA_DEV_REPO_ROOT`/`orca-dev` cuando están
configurados; no se cambia de binario tras un fallo. Estos overrides deben designar
un ejecutable, no una cadena de shell con flags. Sin overrides se resuelve `orca`.
No hace falta una Skill global para consultar esas guías.

Si el equipo desea el descubrimiento nativo de las Skills, revise primero:

```powershell
orca skills install --skill orchestration --skill orca-cli --agent codex --dry-run --json
```

La versión inspeccionada resuelve ese mecanismo a un comando `npx skills@<versión>`
fijado por Orca. Solo si ya existe Node/npx y el dueño aprueba esa instalación, ejecute
el comando soportado sin `--dry-run --json`. No se agrega Node para este paso opcional
ni se copian guías que podrían quedar desincronizadas con el binario.

## Resultado y pruebas

`-Json` devuelve filas estructuradas; no incluye salida cruda de CLI o instrucciones.
Los estados son `PASS`, `MISSING`, `CONFLICT`, `MANUAL`, `UNKNOWN` y
`UPDATE_AVAILABLE` (este último requiere una huella anterior verificada, aún ausente).
Código de salida `0`: todos los controles estructurales solicitados pasan;
`2`: hay pendientes/conflictos/no verificables; `1`: argumentos o precondiciones inválidos.
`-WhatIf` también puede emitir mensajes de PowerShell; no combine su salida con un
consumidor que espere JSON puro.

Un `0` **no acredita** login, cuota, inferencia, permisos de futuras sesiones ni carga
efectiva. `Verify` añade la consulta del runtime, sin abrirlo. Una respuesta inaccesible
desde un sandbox es `UNKNOWN`, no prueba de que Orca esté detenido.

Pruebas sin instalaciones ni red:

```powershell
.\deployment\windows\test-bootstrap.ps1
```

Usan archivos temporales bajo `scratch/`, rutas con espacios y comandos simulados;
no hay switches de simulación disponibles en el bootstrap de producción. Cubren
workstation vacía/parcial/configurada, conflictos, dependencias manuales, segunda
ejecución, `WhatIf`, preservación de configuración e inventario de plugins incompatible.
La CI ejecuta esas pruebas en Windows. El Human reportó que dos usuarios usan el
procedimiento; Codex no inspeccionó independientemente sus máquinas, instalaciones ni
logs. Ese testimonio no demuestra una auditoría completa de instalaciones reales.
El procedimiento es reproducible; los instaladores oficiales resuelven sus releases
vigentes y pueden autoactualizarse. No se promete un lock binario de software externo.

## Fuentes verificadas durante el desarrollo

Consultadas el 2026-10-19; vuelva a verificarlas si un proveedor cambia su instalador:

- [Codex CLI](https://developers.openai.com/codex/cli/) y [despliegue Windows](https://learn.chatgpt.com/docs/enterprise/windows-deployment): instalador nativo PowerShell.
- [Instalador Codex](https://chatgpt.com/codex/install.ps1): parámetros, homes y verificación de descargas.
- [Plugins Codex](https://developers.openai.com/plugins/build/plugins): marketplace estándar; `codex plugin --help` de `0.163.0` confirma instalación CLI/JSON.
- [Instrucciones Codex](https://developers.openai.com/codex/guides/agents-md/): home global y precedencia.
- [Instalación Claude](https://code.claude.com/docs/en/setup), [memoria](https://code.claude.com/docs/en/memory) y [settings](https://code.claude.com/docs/en/settings): instalación nativa y configuración por usuario.
- [Instalación Antigravity](https://www.antigravity.google/docs/install?tab=cli) y [learn](https://www.antigravity.google/docs/commands/learn/): flags de conservación y ruta global adoptada.
- [Orca upstream](https://github.com/stablyai/orca): instalador Windows; ayuda y guías del CLI `1.4.230` para comandos/ciclo de vida.

La prueba funcional de una workstation nueva requiere consentimiento y verificación
específicos; este procedimiento no convierte Orca en dependencia del CORE.
