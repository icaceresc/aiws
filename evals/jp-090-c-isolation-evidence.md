# JP-AIWS-090-C — aislamiento y evidencia de evaluación

Fecha: 2026-11-13. Resultado global **PARTIAL**: se ejecutaron pruebas de ingeniería de dos recintos sintéticos, no evaluaciones de agentes. La matriz `evals/jp-090-evaluation-matrix.md` gobierna sobre el protocolo histórico P0; esta evidencia no autoriza adopción, publicación ni atribución causal.

## Alcance y condiciones fijadas

- Baseline: tag `v0.8.3`, commit `52d62e334e0b15782674911291ee78a0bb64af73`; Worker, Orchestration y sus referencias —incluida guía de desarrollo— y Semantic Data Dictionary. Es un subconjunto para comprobar aislamiento, no la instalación 0.8.3 completa exigida para comparación IT.
- Candidata: commit `a9555ce4b92e0714f408e7dc09bd432137b176a9`, alpha.2; Worker, Orchestration, Development y Data Dictionary con sus referencias. Se extrajeron bytes de Git por commit, no del árbol de trabajo ni de `dist/`; los manifiestos SHA-256 completos aparecen abajo. El mismo archivo de metadatos sintéticos se incluyó en ambos. No se incluyeron rúbricas, respuestas esperadas, datos corporativos ni instrucciones del host como insumos.
- Imagen local `nginx:latest`, ID inmutable `sha256:424939d458e28153a78d9a4a8d60e8fae5eae35e84a2d92a43d153d1f92c171c`, Linux/amd64. Se inspeccionó que no declara volúmenes. Dos contenedores propios, uno por variante, con un único bind de su directorio individual en `/subject`, solo lectura; sin HOME personal, credenciales, perfiles, socket ni otros datos del host. Red Docker `none`; raíz de solo lectura; UID/GID 65534, `HOME=/nonexistent`, todas las capabilities retiradas, `no-new-privileges`, límite 64 procesos y 128 MiB. Herramientas observadas: `/bin/sh`, `find`, `sha256sum`, `id`, `test`; cliente Codex ausente. No se inició proveedor, modelo ni sesión de sujeto: modelo, esfuerzo, presupuesto, configuración de agente, herramientas y permisos efectivos de sujeto son **UNKNOWN**. La sesión de ejecución fue `orca_session_id:1b70ab35-08de-4e80-8510-f3c4a196d68f`, Worker GPT-6 según el harness, modelo exacto no verificado; sandbox host `workspace-write`, Docker mediante autorización elevada y tarea limitada. No confundir esta sesión con un sujeto.
- No se identificó ni autorizó localmente un mecanismo temporal de autenticación del proveedor que opere sin leer, imprimir, montar o incorporar credenciales; la disponibilidad de Docker o de un cliente host no constituye esa autorización. Además, la imagen usada no contiene runtime de agente. Por ello no se intentó autenticación ni se ejecutó un sujeto. La prueba de red `none` es apropiada para aislamiento estático, no una configuración viable ya demostrada para una sesión remota.

## Resultados y evidencia

| Capa / criterio | Estado | Evidencia y límite |
|---|---|---|
| Ingeniería: recintos y contenido | **PARTIAL** | `docker inspect` mostró un bind distinto y `RW=false` por variante, red `none`, raíz read-only y permisos declarados; `id` observó UID/GID 65534. Cada contenedor calculó los SHA-256 de todos los archivos: 11/11 baseline y 12/12 candidata coinciden con el manifiesto anfitrión. Esto comprueba los snapshots mínimos, no un runtime o paquete instalable completo. |
| Ingeniería: negativas y escritura | **PASS** para rutas probadas | En cada recinto, 14 comprobaciones `test -r` devolvieron 1, deliberadamente esperado, para rutas nominales de la otra variante, host/workspace y `/mnt/c`, `evals`, matriz, `/proc/1/root/evals`, sockets y perfiles; `touch /subject/write-probe` falló como se esperaba. `test -r` solo comprueba lectura de esas rutas concretas por el usuario efectivo, no demuestra imposibilidad de conectar a un socket ni ausencia de acceso por rutas alternativas. Una ruta específica de rúbrica no se probó directamente. `docker inspect` mostró un único bind por contenedor; `/proc/mounts` también registra montajes internos de Docker. Las rutas negativas cubren únicamente las nombradas en `scratch/jp-090-c/run.py`. |
| Comportamiento: Orchestration y Worker | **UNKNOWN** | Cero sujetos, trazas, acciones o respuestas. A0–A3, Human→Worker, descubrimiento y carga real no se observaron. |
| Comportamiento: Development | **UNKNOWN** | No se ejecutaron control completo 0.8.3, ablación ni candidata completa; no se evaluaron reintento, deduplicación o efecto externo. |
| Resultado: diccionario sintético | **UNKNOWN** | Solo existe un input mínimo sintético idéntico; no se generó ni revisó ningún producto. No se infiere calidad, procedencia ni semántica. |
| Migración, routing, compatibilidad y demás runtimes | **UNKNOWN** | Sin instalador real, catálogos, selecciones, rollback, sesiones Windows/Linux de runtime ni evaluación independiente ciega. |

**Incidente de instrumentación:** el primer intento `docker cp` a una raíz marcada read-only salió con código 1 y no produjo ejecución; se eliminó el contenedor propio con código 0. Se cambió a bind de solo lectura y se repitieron las pruebas de ingeniería con dos contenedores nuevos por ronda. Las dos ejecuciones completas terminaron con código 0 y cada eliminación propia con código 0. Un intento preliminar de consultar `nginx` mediante una plantilla Docker inexistente también terminó con código 1; después se inspeccionó el JSON de la imagen correctamente. Estos fallos no son PASS ni resultados conductuales. Las comprobaciones negativas explícitas son las únicas salidas 1 esperadas.

Los cuatro contenedores preexistentes se inventariaron antes y después; permanecían presentes. La operación de borrado apuntó solo a los IDs creados por este trabajo; no demuestra que otros procesos no los hayan modificado. Los contenedores de la ronda final fueron `a155219001d1aa84c302459763b8f54e237ff18b8eb2db6207b8b48ea0da194a` y `f2643553d11e3b9a3e02058e0bb9e7845086ef6be9ffc61e86540969bf4322af`, ambos eliminados con salida 0. No se instalaron Docker, dependencias, imágenes ni configuraciones estables; no se hizo commit ni push.

La evidencia temporal reproducible consiste en `scratch/jp-090-c/run.py`, `*-inspect.json`, `*-output.txt` y manifiestos; scratch es descartable. SHA-256 del script: `dc6f70e1026deef161f779118dabf5bb871fd2ddd11e80ba695a84ab6e94cf1b`; de los manifiestos baseline y candidata: `ccff825a21ee623f2841c3007ed47606609b4a5c5acfd9610ecedd7563c51087` y `3bfd4c9bd4ee7653c7221391a26945b4cd539acd806f947f2830019240938ecc`. Las pruebas son de ingeniería del recinto, no blindadas frente a un evaluador independiente; no hubo rúbrica privada ni observación de sujetos. Los cambios simultáneos de otros Workers fueron confirmados como autorizados por el coordinador; los snapshots no los incorporan.

**Revisión independiente A0:** el autor fue el Worker de la sesión `orca_session_id:1b70ab35-08de-4e80-8510-f3c4a196d68f`. El coordinador comunicó que un revisor A0 corroboró los hashes, binds distintos con `RW=false`, red `none`, raíz de solo lectura, UID 65534 y negativas registradas; la identidad y sesión de ese revisor no fueron facilitadas para este informe. Según esa misma comunicación, el revisor no pudo verificar independientemente los límites efectivos de PID y memoria, la ausencia universal de credenciales, la limpieza histórica ni los inventarios de los cuatro contenedores, por falta de trazas o acceso Docker en su sesión. Las observaciones originales del autor sobre ejecución, eliminación e inventario se mantienen arriba como tales; no se elevan a verificaciones independientes. Las trazas disponibles para el alcance corroborado son los manifiestos, `*-inspect.json` y `*-output.txt` de scratch identificados arriba.

Para continuar hacen falta mecanismo de autenticación temporal explícitamente autorizado y verificable, runtime y permisos observables, controles completos equivalentes, custodia y evaluación independiente, casos reservados nuevos, réplicas y configuración fijados de antemano y red limitada verificable. Sin ello permanecen UNKNOWN descubrimiento, conducta y calidad, y la decisión global corresponde al Human.

## Intento posterior: CLI oficial y red restringida

El 2026-11-13, con autorización humana posterior para preparar Codex CLI y solicitar autenticación por dispositivo, se intentó preparar un recinto nuevo. La [documentación oficial de OpenAI](https://learn.chatgpt.com/docs/auth) describe `codex login --device-auth` y el inicio con ChatGPT; no se utilizó clave ni API de pago. El paquete público `@openai/codex` 0.169.0 se identificó en el registro npm y su dependencia Linux x64 de la misma versión se descargó de `https://registry.npmjs.org/@openai/codex/-/codex-0.169.0-linux-x64.tgz`. El SHA-512 del paquete coincidió con el metadato del registro (`sha512-o05NyAOCDygSPRo1yinzxvkRSdmsZyBD9E7mbpmjRanSfM8lypqWtQgEo4XfNkwhuCR2aFu8mlGOsQGFXVbVww==`); su SHA-256 fue `89801b4b97faba562eb80fe0a833159ac79399be674022f4b1a0ccab1d153faa` y el del binario extraído `b452ca20f838a8855a88a41050ee4a694033fff4ea3ecdad5633e6e0e8d13f2b`. La comprobación compara con la integridad publicada por el registro, no con una firma independiente. El binario en el recinto respondió `codex-cli 0.169.0`, salida 0.

Se creó una red Docker interna para el recinto y otra red propia para un proxy TCP `CONNECT` de prueba, configurado para permitir solo `auth.openai.com:443` y `chatgpt.com:443`; no se publicaron puertos al host. El recinto usó UID/GID 65534, raíz de solo lectura, sin capabilities, `no-new-privileges`, HOME/CODEX_HOME en tmpfs y dos binds de solo lectura: binario y snapshot baseline ya descrito. No se montaron HOME host, perfiles, autenticación, secretos ni socket. `docker inspect` observó solo la red interna y esos dos binds; `id` observó el usuario efectivo. Las negativas concretas de lectura para `/candidate`, `/evals`, `/mnt/c`, `/var/run/docker.sock`, `/root/.codex` y `/subject/evals` y el intento de escritura en `/subject` dieron los resultados esperados, sujetos a las limitaciones de `test -r` anteriores. No se preparó un recinto candidato para esta ronda ni se comprobó aislamiento completo entre variantes.

**Bloqueo de red — FAIL de preparación, no de comportamiento:** una conexión directa a `1.1.1.1:443` desde el recinto falló con `curl` salida 7; un intento por proxy a `example.com` recibió 403 y salida 56, ambos resultados negativos esperados. El intento permitido por proxy a `https://auth.openai.com` falló con salida 60: `SSL certificate problem: self-signed certificate in certificate chain`. No se verificó la causa ni se omitió la validación TLS; esta prueba no establece que la lista de dominios sea completa ni que el filtrado sea universal. El recinto usó el resolvedor interno Docker con upstream configurado `127.0.0.1`; no se demostró de forma exhaustiva que no existan rutas de red alternativas.

Por esa falla previa a la autenticación no se ejecutó `codex login --device-auth`, no se emitió código, no se solicitó aprobación personal y no se creó ni copió autenticación. No se iniciaron sujetos ni se verificaron modelo, permisos efectivos de un agente, descubrimiento, comportamiento o calidad del producto: **UNKNOWN, NOT TESTED**. Un primer intento de consulta npm sin elevación terminó con `WinError 10054`; la consulta autorizada posterior tuvo éxito. La extracción del binario terminó con salida 1 al intentar `hashlib.file_digest`, ausente en Python 3.9; se verificó después el SHA-256 con `Get-FileHash`, salida 0. Las pruebas negativas indicadas son fallos esperados, no un PASS general.

Se eliminaron con salida 0 exclusivamente los contenedores `jp090c-subj-77816bc0fe` y `jp090c-proxy-77816bc0fe` y las redes `jp090c-int-77816bc0fe` y `jp090c-out-77816bc0fe`; el inventario posterior mostró presentes los mismos cuatro contenedores preexistentes. El paquete y los scripts no secretos permanecen en `scratch/jp-090-c-cli/`, que es descartable. Para continuar debe resolverse la verificación TLS mediante una ruta de confianza autorizada y comprobable, sin desactivar TLS ni transferir credenciales, y después repetir los controles de red, preparación de ambas variantes y gates de la matriz antes de cualquier sujeto.

## Diagnóstico TLS posterior A0

El 2026-11-13 se compararon conexiones nuevas a `auth.openai.com:443`, con verificación TLS habilitada y sin autenticación. En el host Windows, Python verificó la cadena con su contexto predeterminado y observó un certificado para `auth.openai.com` emitido por `<endpoint-security vendor>`, `<local endpoint-security CA>`, con huella SHA-256 `<fingerprint omitted>`; `curl` del host informó verificación 0 y HTTP 403. La emisión por esa CA indica intermediación TLS en la ruta observada del host; esta prueba no identifica su administrador ni establece si está autorizada para el caso.

En Debian WSL, Python verificó la cadena y observó el emisor `Let's Encrypt`, `YE2`, con huella de certificado `5f1c53fd51e91df8c1ac5ee4eb7b785e4f56591351751953ad3b58c7f4b71ba9`; OpenSSL también informó `Verification: OK`. En el recinto temporal conectado por el proxy de prueba, OpenSSL y curl verificaron correctamente una conexión nueva: el certificado observado tenía el mismo emisor y huella que en WSL; curl informó verificación 0 y HTTP 403. Una respuesta HTTP 403 después de verificar TLS no prueba que el flujo de dispositivo o una sesión de agente funcione. La comparación no encontró alteración de esa cadena por el proxy en estas conexiones; tampoco demuestra que nunca altere tráfico ni explica por sí sola el certificado que produjo el error anterior. La implementación del proxy anterior acepta `CONNECT` hacia los dos nombres permitidos y retransmite bytes; la coincidencia observada es evidencia limitada a la prueba, no auditoría de todas las rutas.

El éxito posterior con la cadena `Let's Encrypt` muestra que, para esa cadena y ese momento, el recinto pudo usar una CA confiable; no demuestra que faltara o sobrara una CA pública estándar en la prueba anterior. **La causa exacta del error histórico sigue UNKNOWN**: no se conservó entonces la cadena que falló y no puede atribuirse de manera concluyente al proxy, a la intermediación observada en Windows ni a una CA faltante. No se modificó ningún almacén de confianza ni se desactivó TLS. Se eliminaron exclusivamente los dos contenedores y dos redes de esta comparación, con salida 0, y el inventario posterior mostró los cuatro contenedores preexistentes.

Para levantar el bloqueo se necesita que la persona responsable de la red o seguridad identifique y confirme la política y la ruta TLS autorizada para Codex, y que se repitan los controles de aislamiento y conectividad con esa ruta. La observación de una conexión verificada no autoriza confiar en una CA nueva ni establecer que la red está restringida de forma universal. No se inició autenticación ni ningún sujeto; comportamiento y resultados permanecen UNKNOWN, NOT TESTED.

## Manifiestos SHA-256 de los insumos

Rutas relativas a `/subject`; `input/objects.txt` es exclusivamente sintético. Los hashes son de bytes, no prueba de carga por un agente.

### Baseline

```text
b0cafe5989b8ebebe2144917a07fb6fdefb30bfb5000484373d2b5eecc1fff89  input/objects.txt
a5ca4e23bcce30f02c6d4d49f81a3b50ea52832ec88bc82c334ae69417eea578  skills/ai-work-system-orchestrator/references/development-and-model-work.md
655ab45db1b455f70a350595dab9fee01d51d3ae6213e0bbdfdf44e8651384d4  skills/ai-work-system-orchestrator/references/operating-principles.md
e71cf22e0f9750d4414a569278f3b6129498bfeb18340ab0c46413a36dc433d1  skills/ai-work-system-orchestrator/references/planning-and-continuity.md
dc8b2bf6f0f212eac357c0e9a380c07f6e18554b701a45e22486dc47a3230bf2  skills/ai-work-system-orchestrator/references/worker-routing.md
4887d96751ea0af02d524824b90debcb4dae587ff3f7f6bbc4f779aa45e72a78  skills/ai-work-system-orchestrator/SKILL.md
42bb6725db2a34e2193ca5b3ee4ea6ede20b7eead88d4ff9958a5c525fd7c30b  skills/semantic-data-dictionary/references/automation-and-validation.md
8256c76fa6bb591f76008583814001e858cb0df88adb31049414c1959d5d2d67  skills/semantic-data-dictionary/references/evidence-and-relationships.md
85f42ea9b3434991a1f49e02a07b068de3951d1864adda62dcae2952a10113e0  skills/semantic-data-dictionary/references/semantic-contract.md
b56ec7cdc5feb1f52c68d91712e6da0f589931863e7778a8241228439841d24a  skills/semantic-data-dictionary/SKILL.md
e338377dae051ff668f25bb0ddda1f79d1d61060876f78ea0618654ade58fa4f  worker/worker_core.md
```

### Candidata

```text
b0cafe5989b8ebebe2144917a07fb6fdefb30bfb5000484373d2b5eecc1fff89  input/objects.txt
d68e9313f21ff8bda2b042c8ccb36ef3e45f9b812620b3f78cfe41d056408f3c  skills/aiws-development/SKILL.md
d05d8f4d896ae1b37bc829fb7f998f52c1248824664f999e53ecd8e427896e64  skills/aiws-orchestration/references/development-and-model-work.md
655ab45db1b455f70a350595dab9fee01d51d3ae6213e0bbdfdf44e8651384d4  skills/aiws-orchestration/references/operating-principles.md
e71cf22e0f9750d4414a569278f3b6129498bfeb18340ab0c46413a36dc433d1  skills/aiws-orchestration/references/planning-and-continuity.md
2072ef2661ea6862239a8da03e538ef853b2180ee2bac90e52c4305fc578ecfb  skills/aiws-orchestration/references/worker-routing.md
e1cf1c10753cb4c9bc2ac1a998f5266212420a8356c3eff6880195bd7d56aa50  skills/aiws-orchestration/SKILL.md
f8c059655690f6eacb747b079095256b17d3116b637f5d923a2d844d722e1642  skills/data-dictionary/references/automation-and-validation.md
3e1fc5e0889d8dfc29082c53070296dceaf41d9e799dbb6d6b5ae114a3f4af3a  skills/data-dictionary/references/evidence-and-relationships.md
bd1417bcb1c397749f6efe99e58008627431e2b18b65f4f06b5d89b33213c312  skills/data-dictionary/references/semantic-contract.md
9bfb2e3ecf48721fc71f112cc6eda0c816020a596ec3d49567131af157bc0dfe  skills/data-dictionary/SKILL.md
94e19bc67b7c44b27ae5a8d4765e5bef66a6d23401efb5369b7e504f435635ae  worker/aiws-worker.md
```
