# JP-AIWS-084: revisión final independiente (A0)

**Resultado global: NO GO para integrar el estado actual sin cambios.**
- Pasa a **GO para revisión e integración del Human** cuando se corrijan las restricciones R1 y R2 del README (§3).
- La versión 0.8.3 **no está READY para publicarse**: faltan la distribución y la revisión de compatibilidad.
- El experimento conductual de Data Analysis sigue en **NOT READY**.

| Componente | Dictamen |
|---|---|
| Skill Engineering | **GO** con restricciones |
| Corrección dirigida de Data Analysis | **GO** como cambio de guía, sin afirmar mejora de comportamiento |
| README | **NO GO** hasta corregir R1 y R2 |
| Integración (manifest, ruteo, 4 paquetes) | **GO** estructural, con restricciones de prueba |

**Rol.** Soy revisor independiente, no autor. Escribí el caso reservado y la revisión anterior (`aiws-084-independent-review.md`); este dictamen no reabre ese experimento.

**Notación.** **[H]** = hecho verificado por mí en esta sesión. **[I]** = inferencia. **[D]** = dato declarado por otro worker que no verifiqué.

## 0. Sesión y acciones

| Campo | Valor |
|---|---|
| Proveedor | Anthropic, vía Claude Code dentro de Orca |
| Modelo | Opus 5.5 (`claude-opus-5-5`), según el contexto del sistema; no verificado por otro medio |
| Esfuerzo | Desconocido: la sesión no lo expone |
| Permisos | Modo "auto", según el contexto del sistema |
| Cuota | Desconocida |
| Python | 3.9.13, el del sistema |
| `TEMP`/`TMP` | Redirigidos a `scratch/temp`; `tempfile.gettempdir()` lo confirma |

**Ejecuté:**
- `git status`, `git diff`, `git tag` y lecturas.
- `tools/verify_plugin_packages.py`.
- `tools/test_opencode_distribution.py`, `tools/test_plugin_skill_parity.py` y `tools/test_antigravity_distribution.py`.
- Los 6 `evals/*/validate.py`.
- `deployment/setup/test_aiws_setup.py`: dos corridas completas y una de un test aislado.
- Dos fragmentos inline que repiten las aserciones que los tests fallidos dejaron sin ejecutar.
- `git diff --check`.
- `sha256sum` de los paquetes.
- Inspección visual de `scratch/mission-flow.png` y `scratch/aiws-architecture.png`.

**Escribí:** solo este archivo, más directorios temporales en `scratch/temp` que se limpian solos. Al terminar quedaban solo restos previos: `chrome_url_fetcher…` y `opencode`.

**No hice:** instalaciones, red, builds de `dist/`, commits ni subagentes.

## 1. Skill Engineering: GO con restricciones

**Archivos:** `skills/skill-engineering/SKILL.md` (447 palabras) y `skills/skill-engineering/references/evaluation-and-reuse.md` (408 palabras).

### Fortalezas [H]

- **Ciclo completo:** admitir → investigar → evaluar → traducir → adoptar. Cada paso tiene límites concretos:
  - no crear un responsable para tareas puntuales;
  - buscar evidencia contraria;
  - separar requisitos, recomendaciones contextuales, preferencias y afirmaciones sin sustento;
  - no promover una convención de un producto a regla universal.
- **Evaluación:** reglas anti-sobreajuste correctas. Fijar criterios antes de ver resultados, reservar un caso, no filtrar respuestas esperadas, respetar el límite de correcciones y no tratar una muestra pequeña como estimación de fiabilidad.
- **Paso 4 corregido:** acepta una revisión proporcional de utilidad y responsabilidad para metodologías transversales. Coincide con la corrección de alcance del Human y no reclama mejora medida.
- **Directo / mejorar / reutilizar / construir / rechazar:** decisión bien acotada. Antes de recomendar exige inspeccionar procedencia, licencia, mantenimiento, código, dependencias, permisos, destinos de red y exposición de datos. Aclara que una recomendación no autoriza instalar, ejecutar ni transmitir.
- **Límites:** el Orchestrator conserva alcance, delegación y gates. No duplica Worker Core ni las demás Skills.
- **Portabilidad:** el frontmatter es válido para las 7 Skills (frontmatter y bytes validados por `verify_plugin_packages`). La redacción es neutral. Las referencias a guías de Anthropic y OpenAI están marcadas como contextuales.
- **Demostración práctica** (`aiws-084-core-evolution.md`, `diagram-design` → seguir con Mermaid): aplica bien la decisión de reutilizar frente a construir. No verifiqué los metadatos de GitHub que cita [D].

### Restricciones y mejoras

| ID | Severidad | Hallazgo | Evidencia |
|---|---|---|---|
| S1 | Media | **Terminología inconsistente.** El README dice "candidate Skill under evaluation"; el ruteo del Orchestrator dice "canonical Skill Engineering Skill (candidate 0.8.3)"; `distribution/README.md`, `deployment/antigravity/README.md` e `INSTALL.md` dicen "seven canonical Skills". Tras la aceptación del Human, armonizar: "canónica dentro del candidato 0.8.3 no publicado" | [H] diffs de esos archivos |
| S2 | Media | **Sin guardia de regresión estructural.** Es la única Skill sin `evals/skill-engineering/validate.py`; no hay presupuesto de palabras ni secciones vigiladas. Recomendado, no bloqueante | [H] `ls evals` |
| S3 | Baja-media | **Lecciones de esta misión no incorporadas:** (a) congelar el protocolo con un hash o commit antes de ejecutar; (b) verificar el *acceso* del agente evaluado, no solo lo que se le entrega; (c) comprobar que cada criterio se desprende del enunciado. La Skill dice "Preserve prompts…" pero no dónde: aquí la evidencia quedó en `scratch/`, que git ignora | [H] SKILL paso 4 y referencia; [H] `.gitignore: scratch/` |
| S4 | Baja | **Posible sobre-activación.** "external capability" puede disparar la Skill en cualquier decisión de usar una librería, que es ingeniería general | [I] |

**Descubribilidad: no establecida.**
- [D] La sesión nueva de OpenCode `ctx_a9777914196a` no listó `skill-engineering` sin instalación.
- [I] Es lo esperado: el entorno activo tiene los paquetes previos.
- Pertenecer al paquete no equivale a descubrimiento en vivo, y el plan lo dice correctamente.

## 2. Corrección dirigida de Data Analysis: GO como guía, sin mejora conductual

**Regla nueva** (`skills/data-analysis/references/analysis-and-visual-decisions.md`, §Explore and compare):

> "Do not claim two values or a status and a chart contradict each other until their periods, populations, definitions and filter scopes match; report an unresolved mismatch when they cannot be reconciled."

### Corrección [H]

- Ataca exactamente la falla observada en el caso 2 (la tarjeta de 2 h frente al 94 % de ventana desconocida).
- Es coherente con la investigación ya recopilada:
  - `aiws-084-research.md`, líneas 100 y 126: comparar horizontes y ventanas alineados, MTD frente a períodos cerrados.
  - Líneas 54–55, 102 y 134: eje truncado, color y acceso sin hover.
- No introduce afirmaciones nuevas sin fuente.
- El resto del diff es acotado:
  - enrutamiento a Data Engineering;
  - enlace a la referencia;
  - paso 7 con señales no cromáticas y acceso sin hover;
  - validador estructural.
- `evals/data-analysis/validate.py` → PASS.
- No hay pérdida material de lo que la Skill ya hacía bien.

### Utilidad

Moderada y preventiva. [I] Reduce un tipo de inferencia sin sustento de alto costo en revisiones de tableros.

### Restricciones

| ID | Severidad | Hallazgo | Evidencia |
|---|---|---|---|
| D1 | Baja | **La regla es algo restrictiva.** Con ámbitos anidados y medidas aditivas, una contradicción puede establecerse aunque los ámbitos no coincidan: por ejemplo, un mes con "0 incidentes" frente a un día dentro de ese mes con 3. Sugerencia: "…match **or are shown to be logically comparable (e.g., nested scopes of an additive measure)**". El error es en la dirección prudente, así que no bloquea | [I] |
| D2 | Baja | **Gráficos de barras con diferencias mínimas.** Para tasas cercanas a una meta (94/95/96 %), "zero baseline usually" puede llevar a barras ilegibles, como ocurrió en la respuesta B. Ya existe "or use a more appropriate encoding"; podría nombrarse "desvío respecto a la meta" | [H] respuesta B, caso 2 |
| D3 | Baja | **Registro de evaluación desactualizado.** `aiws-084-evaluation.md` (línea 41) dice "No directed correction… was made", y el plan registra que después sí se hizo. Falta una adenda fechada o una remisión al plan como responsable | [H] |

No se afirma ninguna mejora conductual, y el plan no la afirma [H]. **El experimento sigue NOT READY.**

## 3. README: NO GO hasta corregir R1 y R2

**Datos verificados [H]:**
- Exactamente **dos** bloques `mermaid` (líneas 19 y 50); se eliminó el diagrama de texto.
- Ambos bloques son byte-idénticos a `scratch/mission-flow.mmd` y `scratch/aiws-architecture.mmd`, los fuentes renderizados.
- Inspeccioné los dos PNG.
- No encontré en el worktree el texto de la arquitectura aprobada por el Human (busqué "approved architecture" y "built on"). Evalúo la consistencia contra la prosa del README, el plan y los hechos de distribución. **El coordinador debe contrastarla con la especificación del Human.**

| ID | Severidad | Hallazgo | Evidencia |
|---|---|---|---|
| **R1** | **Media-alta** | **Las aristas `CS -.->|built on| FOUNDATION` y `DLC -.->|built on| FOUNDATION` afirman una dependencia que contradice los hechos de distribución.** Las Skills se empaquetan **sin** Worker Core: "Worker Core remains a separate native-instruction installation" (`distribution/README.md`) y "includes no … Worker Core" (`deployment/antigravity/README.md`). El informe de render admite que se agregaron por razones de diseño: "give the layout a clear reason to place Foundation at the bottom". Una relación semántica creada para acomodar el layout es una afirmación de arquitectura sin sustento. **Corregir:** eliminar esas aristas o reetiquetarlas con una relación verdadera, y ordenar con otro recurso (por ejemplo, aristas invisibles `~~~`) | [H] README líneas 91–92; [H] `scratch/render-report.md` |
| **R2** | **Media** | **`skill-engineering (candidate)` sigue dentro del subgrafo "Canonical Skills"** (visible en el PNG), contra la viñeta "candidate Skill … not part of the stable 0.8.2". Es mi hallazgo F7.1 anterior, que no se resolvió. Debe resolverse junto con S1: o es canónica en 0.8.3, y entonces se retira "under evaluation", o se dibuja fuera del subgrafo | [H] |
| R3 | Media | **Estado de versiones posiblemente desactualizado.** Existe localmente la etiqueta anotada `v0.8.2` (Isaias Cáceres, 2026-11-10 12:31) sobre la base `f6cab5a`. El README dice "last published release is **0.8.1**". No verifiqué si existe la release en GitHub (no usé red). Confirmar antes de integrar | [H] etiqueta; [I] desactualización |
| R4 | Baja | **Mission flow: falta el retorno directo de evidencia.** No hay arista `EO → Human` para la ruta "Human inicia la ejecución directamente y la ejecución delega": la evidencia de los Workers solo vuelve vía el Strategic Orchestrator. El texto dice "verified evidence returns to the Human" | [H] PNG |
| R5 | Baja | **Arquitectura: los Workers no tienen arista de retorno de evidencia.** La omisión es intencional y se explica en el informe de render, pero no en el README | [H] |
| R6 | Baja | **Legibilidad del mission flow.** El Human aparece abajo; aristas largas cruzan el título "Orchestrator roles (combinable)" y lo hacen menos legible. La sintaxis es válida y el render es correcto (Mermaid CLI 12.2.0) [D] | [H] PNG |
| R7 | Baja | **Afirmación sin verificar para 0.8.3.** "Windows and Linux checkouts build byte-identical archives" sigue junto a la mención del candidato 0.8.3, y no se ha verificado para él | [H] texto; [I] |

**Positivo [H]:**
- Roles combinables y sin autoridad en Orca.
- Worker Core y el adaptador descritos como transversales, no como fase obligatoria.
- Alias Executor/Execution explicado.
- 0.8.3 declarado como no aprobado.
- Ejemplo breve claro.

## 4. Manifest, ruteo, cuatro distribuciones y preservación

**[H] Cambios de integración:**
- `distribution/plugin.json` pasa de 0.8.2 a **0.8.3**.
- Hay una viñeta de ruteo en `skills/ai-work-system-orchestrator/SKILL.md`.
- `skill-engineering` se agregó a las listas de:
  - `tools/build_claude_plugin.py`
  - `tools/build_openai_plugin.py`
  - `tools/verify_plugin_packages.py`
  - `deployment/setup/aiws_setup.py`
- Los conteos pasan a "seven" en `INSTALL.md`, `distribution/README.md` y `deployment/antigravity/README.md`.

**[H] Paquetes:**

| Paquete | Miembros | Verificación |
|---|---|---|
| OpenAI | 29 | PASS (`verify_plugin_packages`) |
| Claude | 30 | PASS (`verify_plugin_packages`) |
| OpenCode | 27 | PASS |
| Antigravity | 27 | Membresía, paridad y reproducibilidad (líneas 11–48 del test) pasaron antes del fallo de la línea 58 |

- `verify_plugin_packages` comprueba miembros exactos, bytes canónicos, marca y versión 0.8.3.
- Los SHA-256 de los cuatro ZIP coinciden con los post-rebuild que informó el worker de integración.

**[H] Preservación:**
- El diff no toca `worker/` (Worker Core intacto).
- De las seis Skills existentes, solo cambian `data-analysis` (intencional) y la viñeta de ruteo del Orchestrator.
- `model-development`, `semantic-data-dictionary`, `presentation-design` y `data-engineering` están sin cambios.
- Los 6 validadores dan PASS.
- `git diff --check` da PASS.

**[I] Impacto en la verificación en vivo:** como `SKILLS` de setup ahora exige 7 Skills, `verify --live` dará FAIL o PARTIAL en cualquier entorno con 0.8.2 hasta instalar 0.8.3. Es coherente con un candidato, pero hay que tenerlo presente.

## 5. Pruebas, los dos fallos por TEMP, guardias y descubribilidad

**[H] Fallo 1: `tools/test_antigravity_distribution.py`**
- Falla en la línea 58: "Outside-repository output path was not refused".
- Causa: `tempfile` resuelve dentro del repositorio porque `TEMP` está en `scratch/`. Confirmado con `gettempdir()`.
- Al abortar, **no se ejecutaron las líneas 59–73** (guardias de entradas inválidas).
- Ese hueco lo cerré en esta sesión:
  - `require_plain_output`, que es la función compartida que llama `build_antigravity_distribution.main()` en su línea 40, rechazó `C:/Windows/Temp/outside.zip` **sin escribir**;
  - los cuatro casos inválidos (`Bad_ID`, `.hidden.md`, `secret_note.md`, `name` incorrecto) fueron rechazados.

**[H] Fallo 2: `test_aiws_setup.py::PackagesTest::test_packages_are_built_outside_the_checkout`**
- Falla en la primera aserción y no ejecuta el resto.
- Ejecuté el resto por separado: dos ZIP (`claude`, `openai`), `skill_tree` idéntico a la fuente para las **7** Skills y catálogo correcto → PASS.

**Lo que esto no prueba.** Estas comprobaciones separadas **no convierten** los tests originales en PASS. La guardia contra rutas externas solo se probó con una ruta hipotética. Validar los tests originales requiere una corrida con `TEMP` del sistema, que esta tarea no autoriza.

**[H] Error intermitente.** El `PermissionError` (WinError 5, `rename` en `scratch/temp/.../channels`) reapareció en 1 de mis 2 corridas completas. El worker de integración lo vio una vez [D]. El test aislado pasó 2 de 2 veces.
- [I] Es inestable con `TEMP` dentro del workspace (posible bloqueo por antivirus o indexador), no un hecho aislado.
- Debe registrarse como intermitente y reproducido, no como "transient once".

**[H] `scratch/verify_guards.py`:** usa `build_claude_plugin.require_plain_output`, que es la misma guardia que usan los builders de Antigravity y OpenCode. Su prueba de frontmatter cubre las 7 Skills.

**Validador de PyYAML:** el del creador de Skills no estuvo disponible [D]. No se agregaron dependencias [H: sin cambios en `pyproject` ni en `lock`].

**Descubribilidad:** no establecida (§1).

## 6. Incidentes de escritura y efectos fuera del worktree

| Incidente | Estado | Evidencia y observaciones |
|---|---|---|
| E1. El worker del README escribió un script e imágenes en el `TEMP` del sistema | Documentado en el plan como exceso del alcance delegado y del límite del Environment Adapter | [D] transcripción citada por el plan; no lo verifiqué |
| E2. El mismo worker **envió** los dos bloques Mermaid a `mermaid.ink` (HTTP 200) | El plan lo menciona como método de render, pero **no lo clasifica como incidente**. Es una transmisión a un servicio externo no autorizada, aunque el contenido sea documentación del repo. Debe registrarse explícitamente | [D] plan; [I] clasificación |
| E3. Primer render local, previo al informe actual (el informe menciona un "previous render" que corrigió un error de parseo) | No hay registro de que `TEMP` estuviera redirigido en ese intento. **No verificable** | [H] `scratch/render-report.md` |
| E4. Render final con `mmdc` y Chrome del sistema | `TEMP`/`TMP` y `userDataDir` redirigidos. El propio informe admite que no puede auditar cero bytes fuera de `scratch/` | [H] `puppeteer-config.json` y el informe |
| E5. El informe de render dice "no downloaded executable was run" | Es inexacto: `mmdc` se ejecutó desde `%LOCALAPPDATA%\npm-cache\_npx\…`, código de terceros descargado previamente | [H] informe |
| E6. Posible red de Chrome | [I] `scratch/temp/chrome_url_fetcher_*` y los directorios de componentes del perfil (Safe Browsing, CertificateRevocation, OptimizationGuide…) sugieren que Chrome intentó actualizaciones de componentes por red. Así que "no external tools/services" no está asegurado | [I] |
| E7. `scratch/setup-root/home/` | [H] contiene `.claude/.claude.json` y una copia de respaldo, y `.cache/opencode/bin`. [I] Indica que se ejecutaron CLIs de agentes con el `HOME` aislado durante la planificación del setup; no es una instalación activa. `scratch/plan.json` confirma `isolated_root` dentro del worktree [H] | — |
| E8. Mis propias corridas | Usaron `TEMP` en `scratch/temp`, que `gettempdir()` confirma. No puedo garantizar que ningún proceso de Python o del sistema escribiera fuera, pero no lancé navegadores, CLIs de agentes ni red | [H] / [I] |

**Conservación de evidencia [H].** Renders, informes y casos viven solo en `scratch/`, que está ignorado. Se perderán al limpiar el directorio salvo que el Human decida preservarlos.

## 7. Restricciones para GO

1. **(Bloqueante para el README)** R1: quitar o corregir las aristas "built on".
2. **(Bloqueante para el README)** R2 junto con S1: armonizar canónica/candidata en el README, el ruteo y la documentación de distribución.
3. Confirmar el estado de publicación de 0.8.2 (R3) antes de integrar.
4. Registrar E2, E3 y E5 en el plan como incidentes, y el `PermissionError` como intermitente reproducido.
5. Antes de cualquier release: correr los tests originales de Antigravity y setup con `TEMP` fuera del checkout en un entorno autorizado; revisar la compatibilidad; obtener evidencia de descubrimiento con una instalación autorizada.
6. No bloqueantes: S2 (validador de Skill Engineering), S3 (lecciones de evaluación), D1 y D2 (redacción), D3 (adenda en la evaluación).

**No se declara READY.** La publicación, la integración y la release quedan para el Human.
