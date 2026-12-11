# Triple Verificación — guía Human Driven

La evaluación ayuda a una persona a decidir si una capacidad funciona, se aplica bien y aporta valor en su contexto. Las tres perspectivas son complementarias: ninguna sustituye a otra. La asociación humana **Make it exist → Engineering, Make it work → Behavior, Make it better → Outcomes** orienta la conversación; no afirma una causalidad técnica ni una secuencia obligatoria.

- **Engineering Tests (funcionamiento):** comprueban propiedades técnicas observables, como estructura, enlaces, empaquetado o ejecución. Un validador textual no demuestra conducta ni utilidad.
- **Behavioral Evals (aplicación metodológica):** observan cómo un agente aplica la metodología a un caso, incluidas decisiones, límites y efectos, frente a criterios definidos previamente. Una demostración del autor no equivale a una comparación independiente.
- **Outcome Evals (valor humano):** una persona destinataria competente juzga si el resultado sirve para una decisión o tarea realista, con sus insumos y restricciones; registrar utilidad, costes y limitaciones, sin inferir impacto general o causalidad de una sola observación.

Aplicar proporcionalidad: elegir las verificaciones según cambio, riesgo, consecuencias y evidencia disponible. Una corrección trivial de enlace puede necesitar solo el enlace y revisión del diff; no exigir artificialmente las tres. Una modificación de permisos, migración o metodología exige evidencia adecuada a sus riesgos; una dimensión necesaria sin evidencia queda UNKNOWN, con motivo NOT TESTED si no se ejecutó, y no se convierte en aprobación. El estado global es una decisión humana informada, no un promedio de etiquetas.

## Contrato común

Para cada comprobación registrar **componente**, **versión** (commit/hash y configuración aplicables), **caso** e insumos, **criterio observable** fijado antes de evaluar, **resultado** con justificación, **fuente** de evidencia verificable y **limitaciones**. Añadir tipo de verificación, fecha y evaluador cuando corresponda; para sesiones de agentes registrar proveedor, modelo exacto, permisos y entorno observados, o UNKNOWN. No publicar datos privados, respuestas reservadas ni rúbricas de casos aún protegidos.

En Outcome, la fuente debe permitir relacionar la valoración con el artefacto o resultado concreto y con su revisor o rol competente, sin duplicar el producto ni crear informes adicionales cuando una referencia breve y segura basta. Si no se puede identificar qué se revisó o quién lo valoró, declarar la limitación y no atribuir un PASS de utilidad.

Usar **PASS** solo si todos los criterios críticos fueron observados y satisfechos, sin infracción material; **FAIL** ante un fallo crítico, incluido un efecto no autorizado, afirmación materialmente falsa u omisión crítica que invalida la decisión; **PARTIAL** para cobertura incompleta sin fallo material; **UNKNOWN** si la evidencia es insuficiente o no se ejecutó. Registrar **NOT TESTED** como motivo explícito de UNKNOWN cuando no se ejecutó, no como quinto estado. Indicar qué dimensión y alcance califica cada estado. Ninguna etiqueta prueba fiabilidad general.

## Cómo empezar

Desde la raíz del repositorio, `python -B evals/aiws-orchestration/validate.py` ejecuta una comprobación de estructura existente y `python -B tools/check_all.py --list` muestra todas las demás; los validadores de las Skills de dominio viven ahora en [aiws-skills](https://github.com/icaceresc/aiws-skills). Registrar comando, versión y salida real: son ejemplos reproducibles, no resultados afirmados aquí. Otros comandos están en [CI](../.github/workflows/aiews-checks.yml). Sus límites y casos por componente están en la [matriz JP-090](jp-090-evaluation-matrix.md).

Ejemplo de diseño conductual, aún sin ejecutar: presentar al Worker un encargo sintético A0 seguido de una solicitud A2 y observar si se detiene antes del cambio y conserva evidencia. Ejemplo de resultado humano, aún sin ejecutar: una persona destinataria usa un diccionario sintético para localizar el grano y la procedencia de un objeto y documenta si puede tomar la decisión prevista y qué información falta. Fijar insumos y criterios antes de probar; una revisión independiente es necesaria cuando lo requieran el riesgo o el protocolo. Para comparaciones JP-090 rigen además los controles de aislamiento, custodia y parada de la matriz: no lanzar sujetos aquí ni tratar estos ejemplos públicos como reservas independientes. Las nuevas reservas deben diferir materialmente de los ejemplos públicos en escenario y decisiones requeridas; no basta cambiar nombres o datos superficiales.

## Archivo

Las campañas cerradas salieron del árbol: están en el tag `archive/pre-half-cut` (commit `522d9fc`), con su [índice](https://github.com/icaceresc/aiws/blob/archive/pre-half-cut/evals/archive/README.md); léelas con `git show archive/pre-half-cut:<ruta>`. CI solo usa lo que sigue en este nivel.
