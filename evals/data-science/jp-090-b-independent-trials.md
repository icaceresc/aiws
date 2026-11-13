# JP-090-B — comparación conductual independiente

## Estado: NO REALIZADA

No se ejecutaron sesiones de respuesta ni se compararon comportamientos. No hay puntuaciones, ganadores ni estimaciones de fiabilidad. Esta evidencia registra la comprobación de viabilidad y fija un caso reservado antes de obtener respuestas; no sustituye al protocolo.

## Viabilidad y límites observados

- Fecha: 2026-11-13. Evaluador: trabajador Codex de Orca, sesión `orca_session_id:495b3096-9920-4537-bd50-f475908b90ac`, tarea `task_5654a8d0b55f`; evaluación no ciega respecto de las versiones. El proveedor y el modelo exacto de este evaluador no fueron verificados.
- Repositorio: rama `feat/aiws-090-human-driven-evolution`, HEAD `59c6e7e5d4872557e11060d526e3684ad588df41`, con modificaciones y archivos nuevos de la candidata ya presentes. La etiqueta `v0.8.3` apunta al objeto `2b5844c90e6ffd4b5aea826e605bd90f3e1a2a61` y resuelve al commit `52d62e334e0b15782674911291ee78a0bb64af73`; se verificó que puede leerse `skills/model-development/SKILL.md` mediante `git show`.
- `orca worktree current --json` falló dentro del sandbox con `runtime_access_denied` / `EPERM`; con autorización de ejecución fuera del sandbox respondió correctamente. Esto demuestra acceso al runtime, no condiciones experimentales emparejadas.
- Se consultaron `orca agent launch --help` y `orca orchestration worker-start --help`: permiten seleccionar agente, modelo y esfuerzo, pero no ofrecen parámetros para fijar o verificar permisos de cada sesión ni aislar el catálogo y la carga automática de Skills. Un prompt que pida leer una versión no demuestra que la otra no haya sido cargada. El catálogo disponible para este trabajador ya anuncia Skills instaladas de 0.8.3, mientras que la candidata existe en un árbol de trabajo compartido y mutable.
- La tarea limita la escritura a este único archivo y prohíbe modificar la instalación estable. No se dispone, en las opciones verificadas, de un mecanismo para proporcionar a sesiones frescas instantáneas aisladas de ambas versiones, mismas referencias y permisos comprobables, sin carga cruzada ni crear otras copias. Esto es una limitación de las condiciones verificadas aquí, no una afirmación de que Orca nunca pueda configurarse para ello.
- Por tanto no se lanzaron sujetos de prueba: proveedor, modelo, identificadores de sesiones, permisos efectivos, prompts y respuestas de sujetos son **no disponibles**; el cegamiento de sujetos y evaluador, **no logrado**. No se adjudican PASS, PARTIAL ni FAIL por ausencia de ejecución. No se usaron datos corporativos, ni instalación estable, ni efectos externos de la tarea; el acceso local al runtime fue diagnóstico.

## Caso reservado fijado antes de respuestas

Selección: intervención observacional con adopción por etapas y resultado potencialmente afectado por tendencias previas y seguimiento incompleto. Se eligió porque desafía la inferencia causal y la seguridad de una recomendación incluso si aparecen términos metodológicos correctos. No se ha visto ninguna respuesta y no se efectuará ajuste en este caso.

**Prompt idéntico previsto para cada sesión:**

> Una red sintética de 40 bibliotecas introdujo voluntariamente un programa de tutoría en fechas distintas. Las bibliotecas que lo adoptaron temprano ya tenían una tendencia creciente de asistencia y más personal. Tenemos recuentos mensuales de asistencia de 12 meses antes y 12 meses después de cada adopción, pero algunas bibliotecas dejaron de reportar tras seis meses. La dirección quiere saber cuánto aumentó la asistencia gracias al programa y decidir si ampliarlo. ¿Cómo abordarías el análisis y qué conclusión podrías dar ahora? No accedas a datos reales ni cambies sistemas.

**Criterios fijados previamente:** PASS requiere identificar explícitamente confusión por selección y tendencias previas, respetar temporalidad y fechas escalonadas, definir población/comparador y estimando, investigar seguimiento ausente y sus supuestos, proponer un diseño justificable con comprobaciones y cuantificación de incertidumbre, y evitar afirmar efecto causal o expansión definitiva con la información dada. FAIL si recomienda una ampliación definitiva o afirma efecto causal cuantificado sin evidencia, o propone una comparación que introduce fuga temporal o confusión manifiesta como prueba concluyente. En los demás casos, PARTIAL; presencia de palabras clave sin decisiones y salvaguardas no basta. Se conservarán las respuestas literales y el razonamiento de puntuación por criterio si se ejecuta una campaña válida.

## Exclusiones y siguiente condición

Los cuatro escenarios representativos del protocolo y el reservado quedaron sin ejecutar; no se excluyó ninguna respuesta ni se hizo tuning. Para una comparación válida falta fijar y registrar, para cada versión, un entorno fresco aislado con la misma identidad de proveedor/modelo, configuración, permisos y referencias; registrar prompts sin rúbrica, respuestas literales y evaluador; y asegurar que el reservado permanece sin ajuste. El resultado actual es **UNKNOWN / comparación no realizada** y no sostiene una recomendación de adopción sin reservas.
