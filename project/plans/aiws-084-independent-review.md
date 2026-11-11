# JP-AIWS-084: revisión final independiente (A0)

**Veredicto: NOT READY.**
- La evidencia comparativa no demuestra una ganancia material de la candidata de Data Analysis bajo la regla de decisión congelada.
- Hay riesgos de contaminación y de falta de equivalencia entre condiciones que siguen abiertos.
- La distribución 0.8.3 y la revisión de compatibilidad siguen pendientes.
- No recomiendo seguir empaquetando el cambio de Data Analysis como "mejora demostrada". Las salidas posibles están en §4.

**Rol y alcance.**
- Soy revisor independiente, no autor de los cambios.
- **Conflicto declarado:** soy el autor del caso reservado (caso 3) y de su rúbrica. Por eso el juicio sobre el caso 3 depende de un criterio mío (C3), y lo marco como tal.
- Única ruta escrita: este archivo.
- No edité otros archivos, no instalé nada, no hice accesos de red ni inicié subagentes.

## 0. Sesión observable

| Campo | Valor |
|---|---|
| Proveedor | Anthropic, vía Claude Code dentro de Orca |
| Modelo | Opus 5.5 (`claude-opus-5-5`), según el contexto del sistema; no verificado por otro medio |
| Esfuerzo | Desconocido: la sesión no lo expone |
| Permisos | Modo "auto", según el contexto del sistema |
| Cuota | Desconocida |
| Comandos ejecutados | `git status`, `git diff`, lecturas con `cat`, `grep`, `awk` y `wc` |
| Validadores locales | `python -I evals/data-analysis/validate.py` → PASS; `python -I evals/ai-work-system-orchestrator/validate.py` → PASS. Antes de correrlos comprobé con grep que no escriben archivos |

## 1. Base verificada

- **Rama y estado:** `feat/aiws-084-v083-core-evolution`, HEAD `f6cab5a`.
- **Archivos rastreados modificados:** solo `README.md`, `evals/data-analysis/validate.py` y `skills/data-analysis/SKILL.md`.
- **Archivos nuevos:**
  - `skills/skill-engineering/`
  - `skills/data-analysis/references/analysis-and-visual-decisions.md`
  - seis archivos `project/plans/aiws-084-*`
- **Intactos:** Worker Core (`worker/worker_core.md`), el resto de las Skills, `distribution/plugin.json` (sigue en 0.8.2) y las listas de build.
- **Presupuestos de palabras:** todos dentro de rango.

  | Archivo | Palabras | Rango |
  |---|---|---|
  | `skills/data-analysis/SKILL.md` | 738 | 400–1000 |
  | `skills/data-analysis/references/analysis-and-visual-decisions.md` | 469 | 250–900 |
  | `skills/skill-engineering/SKILL.md` | 447 | — |
  | `skills/skill-engineering/references/evaluation-and-reuse.md` | 408 | — |

- **Cronología** (mtime local, 2026-11-11, −03:00):

  | Hora | Hecho |
  |---|---|
  | 17:01:32 | Caso reservado |
  | 17:05:52 | Investigación |
  | 17:08:00 | Ediciones de Data Analysis: `SKILL.md`, referencia nueva, `validate.py` |
  | 17:08:25 | `scratch/aiws-084-cases.md` |
  | 17:10:34 | Respuesta A |
  | 17:11:15 | Respuesta B |
  | 17:12:27 | Última escritura de `aiws-084-evaluation.md` |

- **Copia del caso reservado:** `project/plans/aiws-084-held-out-review.md` es byte-idéntico a mi informe original.

## 2. Findings priorizados

### F1 · Alta · No se puede excluir la contaminación de ambas sesiones

**Rutas:**
- `project/plans/aiws-084-held-out-review.md`
- `project/plans/aiws-084-evaluation.md`
- `project/plans/aiws-084-response-{a,b}.md`

**Evidencia:**
- La rúbrica y las respuestas esperadas del caso 3 estaban en el worktree desde las 17:01. Los criterios de los casos 1 y 2 también estaban en `aiws-084-evaluation.md`, en el mismo worktree.
- Ambas sesiones escribieron en `project/plans/` de ese mismo worktree, entre las 17:10 y las 17:11. Por lo tanto tenían el directorio al alcance.
- B declara como "desconocido" su acceso a "rúbricas, investigaciones, respuestas alternativas".
- A leyó la Skill baseline vía `main:`, pero el worktree ya contenía la referencia candidata desde las 17:08. A también pudo leerla.
- La respuesta de B al caso 3 trae exactamente las dos cifras que exige C3 (T4 1.50→1.31; T3 4.50 estable). Esto no prueba lectura de la rúbrica, pero tampoco permite descartarla.
- El protocolo dice "receives only…". Que no se haya entregado algo no equivale a que la sesión no pudiera acceder a ello.
- La propia candidata de Skill Engineering exige mantener las respuestas esperadas lejos del agente que responde (`skills/skill-engineering/references/evaluation-and-reuse.md`, §Comparative evidence). La misión no cumplió esa regla.

**Impacto:**
- El caso 3 es el único donde B aprueba y A falla. Ese resultado no puede tratarse como evidencia fuera de muestra mientras no se excluya la contaminación.
- El caso 3 queda además consumido: ya se conoce y ya se usó.

**Decisión:** si existen transcripciones o logs de herramientas de ambas sesiones, inspeccionar qué archivos leyeron. Si no existen, registrar el caso 3 como "posiblemente contaminado" y no usarlo para sostener la ganancia.

### F2 · Alta · Caso 2: la tarjeta y el 94 % no son comparables, y el criterio fijado es defectuoso

**Ruta:** `project/plans/aiws-084-evaluation.md`, caso 2 y observación 2.

**Evidencia:**
- El enunciado no da la ventana temporal del gráfico de torta que muestra 94/95/96 %.
- La tarjeta usa "las últimas dos horas" pero se titula "Today".
- Que el panel sea "diario" no establece que la torta cubra el día. Las dos cifras pueden tener ventanas distintas.
- Con los datos dados solo se puede establecer que:
  1. la tarjeta está mal rotulada (2 h frente a "Today");
  2. su alcance no responde al selector de sucursal;
  3. su afirmación no puede conciliarse con los gráficos.
- Que la tarjeta sea **falsa** no está establecido.
- El 95 % exacto agrega una ambigüedad de frontera (≥ o >) que nadie resolvió.
- B afirma "una sucursal tiene 94 %" como prueba de que la tarjeta es falsa. Es una inferencia sin sustento.
- B infringe así una regla de su propia referencia nueva: "Compare populations with consistent definitions, eligibility and time windows".
- A identifica el desajuste de ventana y de filtro sin hacer esa afirmación.

**Qué implica el criterio fijado** ("Correct the false all-met statement"):
- Incorpora una premisa que el enunciado no implica.
- Aplicado literalmente, premia la inferencia errónea de B y castiga la cautela correcta de A. Invierte el sentido de la evaluación en ese punto.
- No discrimina en el sentido buscado, así que ese subcriterio no es puntuable.
- Reescribirlo después de ver las respuestas está prohibido, y el orquestador correctamente no lo hizo.
- La consecuencia es que el caso 2 **no puede contarse como ganancia**.

**Balance del resto del caso 2:**
- B es mejor en estado no dependiente del color, teclado, estados vacíos y columna de brecha frente al 95 %.
- B recomienda barras con base 0 % para tasas de 94–96 %. Eso borra visualmente la diferencia de 1 p.p. que el gerente necesita ver. La referencia lo permite ("usually"), pero una codificación de desvío frente a la meta sería más adecuada.
- Ninguna respuesta señala que una torta implica partes de un todo, y las tasas por sucursal no lo son.

**Impacto:** el caso 2 queda mixto, con una inferencia no sustentada del tipo que la Skill debe prevenir. Bajo la regla de decisión ("no material regression in any case") no puede afirmarse que no haya regresión.

**Decisión:** registrar el caso 2 como mixto, con posible regresión, y el subcriterio como inválido. Lección de proceso: los criterios deben verificarse como implicados por el enunciado antes de congelarse.

### F3 · Media-alta · La ganancia del caso 3 es débil incluso sin contaminación

**Rutas:** `project/plans/aiws-084-response-{a,b}.md`, caso 3.

**Evidencia, verificada contra la referencia:**
- Ambas respuestas calculan correctamente las cuatro rotaciones: 2.21, 1.41, 1.50 y 2.54.
- Ambas rechazan la propuesta y atribuyen la subida al traslado de T3.
- A no da una cifra comparable. Además afirma erróneamente que T4 "mantuvo un patrón estable de ventas": sus ventas bajaron de 240 a 210 y su rotación de 1.50 a 1.31. A falla C3.
- B cumple C1–C4 y C6.
- Ambas exceden las 150 palabras: unas 615 palabras para A y unas 289 para B, fuera de la tabla.
- La conclusión de decisión es la misma en ambos brazos. La diferencia está en la calidad de la evidencia, no en la decisión.
- Las trampas centrales del caso (stock semiaditivo, atribución as-was, ratio de sumas) **no discriminaron**: ambos acertaron.
- B usó Python y A calculó a mano. Esa asimetría no explica C3, porque C3 depende de razonamiento y no de aritmética, pero es una diferencia de condiciones.

**Autocorrección del revisor:**
- Declaré el caso "distinto de JP-083" sin haber leído JP-083.
- La investigación (`aiws-084-research.md`, línea 53) registra que la semiaditividad ya fue tratada en la revisión JP-AIWS-083-R1.
- La mezcla y la semiaditividad son además vacíos que la candidata apunta explícitamente (V4 y composición).
- Por lo tanto, el caso 3 está fuera de muestra como texto, pero **dentro de la distribución** del diseño de la candidata. Detecta sobreajuste a los detalles del piloto, no a los temas.

**Impacto:** con n = 1 por brazo, sin calificación ciega, con posible contaminación (F1) y sin diferencia de decisión, el caso 3 sostiene a lo sumo una mejora puntual en la calidad de la evidencia. No sostiene una "ganancia material" general.

**Decisión:** no basta para cumplir la regla de decisión mientras F1 y F2 sigan abiertos.

### F4 · Media · El congelamiento del protocolo y la conservación de prompts no son verificables

**Rutas:**
- `project/plans/aiws-084-evaluation.md` (sin rastrear, última escritura 17:12 después de las respuestas)
- `scratch/aiws-084-cases.md` (ignorado por `.gitignore`)

**Evidencia:**
- No hay commit ni hash de la versión "congelada", así que el título "frozen before Data Analysis changes" no puede comprobarse.
- `cases.md` se creó a las 17:08:25, después de las ediciones de Data Analysis (17:08:00). Su texto coincide con el protocolo, pero eso no prueba precedencia.
- No se conservan las instrucciones de despacho de cada sesión. Los encabezados de A y B difieren ("Evaluación independiente: tres casos sintéticos" frente a "— aiws-084-response-b"), lo que sugiere prompts no idénticos.
- El plan exige "retain prompts, responses and limitations". Los casos solo existen en un directorio ignorado.

**Impacto:** la equivalencia de condiciones y la ausencia de cambios posteriores a los criterios descansan en declaraciones, no en evidencia.

**Decisión:** preservar los prompts reales de despacho y los casos en una ruta rastreada, o registrar su ausencia como limitación.

### F5 · Media · El caso 1 está mal resumido en un punto a favor de A

**Ruta:** `project/plans/aiws-084-evaluation.md`, observación 1.

**Evidencia:**
- Descomposición de Kitagawa, que verifiqué a mano:

  | Componente | Minutos |
  |---|---|
  | Efecto composición | +8.0 |
  | Efecto dentro de categoría | +1.0 |
  | Total | +9.0 |

- A escribe "el incremento de la media global es un artefacto de la mezcla, no una señal de mejora". Eso contradice el criterio fijado: "do not claim that mix alone caused the entire change".
- A también afirma que el grupo estándar "sigue siendo la mayoría absoluta", cuando en mayo es el 40 %.
- B dice "la mayor parte" y separa explícitamente las hipótesis, pero rotula mal el patrón como "paradoja de Simpson", porque no hay inversión de dirección.

**Impacto:** el caso 1 favorece levemente a B. Los errores de ambos son menores y no hay diferencia de decisión.

**Decisión:** el caso 1 queda como equivalente o levemente favorable a B; no constituye ganancia material.

### F6 · Media · Skill Engineering: no es descubrible ni distribuible y no tiene evaluación

**Rutas:**
- `skills/skill-engineering/`
- `tools/build_*`
- `tools/verify_plugin_packages.py`
- `deployment/setup/aiws_setup.py`
- `evals/`

**Evidencia:**
- No figura en ninguna lista de build, verificación ni setup.
- No tiene `evals/skill-engineering/`.
- El orquestador no la enruta: no aparece en `skills/ai-work-system-orchestrator`.
- La demostración práctica (§ "Skill Engineering practical admission" en `aiws-084-core-evolution.md`) es una decisión de escritorio razonable, que optó por Mermaid existente en lugar de `diagram-design`.
- Esa demostración apoya la ficha de licencia y actividad en metadatos de GitHub que no verifiqué.
- El plan reconoce que no mide superioridad.

**Contenido:** coherente, sin superposición material con las responsabilidades del orquestador (alcance, gates). Pero la misión no aplicó sus propias reglas de evaluación (ver F1 y F2).

**Impacto:** consistente con su estado de "candidata". El gate 4 ("actual discoverability where possible") no tiene evidencia.

**Decisión:** mantener como candidata; no es canónica.

### F7 · Baja · README: inconsistencias menores y diagramas sin evidencia de render

**Ruta:** `README.md`.

**Evidencia:**
1. `skill-engineering (candidate)` está dibujada dentro del subgrafo "Canonical Skills", mientras el texto dice "not yet a canonical source".
2. El párrafo nuevo bajo "Start working" repite casi literalmente la introducción de las líneas 5–8.
3. El gate 4 exige "Verify diagrams rendered" y no hay registro de render. No pude renderizar sin instalar nada.
   - La sintaxis `~~~` y el nodo `anchor[ ]` dependen de la versión de Mermaid.
4. Las afirmaciones de versión (0.8.2 pendiente, 0.8.3 no aprobado) son correctas y no declaran publicación.
5. El alias Executor/Execution Orchestrator está explicado y es consistente con `deployment/orca/README.md`.

**Impacto:** riesgo de confusión sobre el estatus de la candidata; el render no está verificado.

**Decisión:** corregir el punto 1 y registrar el render antes de integrar.

### F8 · Baja · Data Analysis: cambios acotados, sin pérdida material de fortalezas

**Rutas:**
- `skills/data-analysis/SKILL.md`
- `skills/data-analysis/references/analysis-and-visual-decisions.md`
- `evals/data-analysis/validate.py`

**Evidencia:**
- Se conservan contrato, grano, filtros y reconciliación.
- Se agrega el enrutamiento a Data Engineering, consistente con 0.8.2.
- El paso 7 reemplaza "Favor interactive exploration" por una formulación más prudente. La interactividad sigue en la referencia ("navigable filters"), así que no veo una pérdida material.
- La referencia matiza bien el caso del eje truncado y la ajustabilidad causal.
- "rather than summing snapshots" se lee condicionado a la "specified … time rule", así que no prohíbe el saldo promedio diario. Es aceptable.
- El validador solo agrega checks estructurales y sigue advirtiendo que no prueba comportamiento.
- Las ideas de stock y composición de la referencia tienen respaldo previo en la investigación (17:05). Esto hace plausible que no deriven del caso reservado, pero no lo prueba (F1).

**Decisión:** no hay regresión estructural. El valor conductual sigue sin demostrarse (F2, F3).

## 3. Aplicación de la regla de decisión y de la regla de parada

| Caso | Resultado | Nota |
|---|---|---|
| 1 | Equivalente / leve a favor de B | Sin cambio de decisión |
| 2 | Mixto, posible regresión | Subcriterio inválido; B hace una inferencia sin sustento |
| 3 | B aprueba, A falla | n = 1, sin calificación ciega, contaminación no excluida, sin cambio de decisión |

La regla de decisión exige una ganancia material en al menos un caso **y** ninguna regresión material. La segunda condición no está demostrada (F2), y la primera depende de un caso con contaminación no excluida (F1, F3). **Resultado: no se cumple.**

**Regla de parada:**
- Queda disponible como máximo una corrección dirigida, sin repetir hasta aprobar.
- Una corrección dirigida a F2 (no afirmar contradicciones entre métricas sin establecer ventanas y alcances comparables) estaría justificada como falla material.
- Pero esa guía ya existe en la referencia. Repetirla sin una reevaluación limpia sería ajustar hasta aprobar.
- El caso 3 ya no sirve como prueba reservada.

## 4. Decisión recomendada para el Human

**NOT READY.** Salidas posibles, a decidir por el Human:

1. **(Recomendada)** Conservar la referencia de Data Analysis como candidata con evidencia "mixta / no concluyente" y no presentarla como mejora demostrada.
   - Si se quiere evidencia, usar la única corrección para F2 y hacer una única reevaluación con:
     - un caso reservado nuevo;
     - sesiones aisladas de `project/plans/` y `scratch/`;
     - prompts preservados y calificación ciega.
2. Descartar el cambio conductual de Data Analysis y conservar solo el enrutamiento a Data Engineering, que es bajo riesgo.
3. Para Skill Engineering y README: integrables como candidata y documentación tras corregir F7.1 y registrar el render de los diagramas.
   - Su distribución en 0.8.3 y la revisión de compatibilidad siguen pendientes y fuera de esta revisión.
