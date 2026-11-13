# A.I.W.S.

**Guiado por personas. Potenciado por IA.**

Una forma portable de trabajar con IA: las personas marcan el rumbo y conservan la autoridad; los agentes ayudan a convertir ideas en trabajo delimitado y verificable.

**Más señal. Menos ruido.**

**Hazlo existir. Haz que funcione. Hazlo mejor.**

Rigor sin burocracia · Autonomía sin irresponsabilidad · Excelencia sin perfección

[Inicio](#inicio) · [Versión estable v0.9.0](https://github.com/icaceresc/ai-work-system/releases/tag/v0.9.0) · [Documentación](#documentación)

[<img src="assets/flags/gb.svg" alt="English" width="100">](README.md) · [<img src="assets/flags/py.svg" alt="Español" width="100">](README.es.md) · [<img src="assets/flags/de.svg" alt="Deutsch" width="100">](README.de.md) · [<img src="assets/flags/jp.svg" alt="日本語" width="100">](README.ja.md)

## Cómo funciona

La **persona** define el objetivo y los límites, toma las decisiones importantes y acepta el resultado.

**AIWS Orchestration** ayuda a definir y coordinar el trabajo, revisa la evidencia y puede trabajar directamente o delegar. **AIWS Worker** orienta al agente que realiza una tarea delimitada e informa sus resultados; una persona también puede trabajar directamente con un Worker. Las **Skills** aportan métodos para distintos tipos de trabajo. Los **DLC** opcionales son Skills externas que la persona u Orchestration pueden seleccionar para una misión; quedan fuera del paquete canónico y no agregan autoridad. Orca es opcional.

![Arquitectura: la persona dirige Orchestration o un Worker; las Skills canónicas y los DLC opcionales aportan métodos a ambos, y el Environment Adapter opcional aporta contexto al Worker.](assets/aiws-architecture.svg)


## Flujo de misión

Un agente puede coordinar y trabajar directamente o delegar tareas delimitadas. Una persona también puede trabajar directamente con un Worker.

![Flujo de misión: dos recorridos parten de la persona. Directo: un Worker ejecuta la tarea y devuelve resultado y evidencia. Coordinado: Orchestration planifica, trabaja o puede delegar en un Worker, y verifica la evidencia. Ambos terminan en un Human Gate.](assets/mission-flow.svg)


## Áreas de especialidad

A.I.W.S. 0.9 tiene dos tríadas complementarias:

| Datos | Tecnología |
| --- | --- |
| Ingeniería de datos: pipelines de datos confiables | [Desarrollo](skills/aiws-development/SKILL.md) (`aiws-development`): creación y revisión de software |
| Análisis de datos: comprender y comunicar los datos | [Infraestructura](skills/aiws-infrastructure/SKILL.md) (`aiws-infrastructure`): sistemas, operaciones y confiabilidad |
| Ciencia de datos: estadística, experimentos y modelos predictivos | [Ciberseguridad](skills/aiws-cybersecurity/SKILL.md) (`aiws-cybersecurity`): seguridad defensiva y validación |

Otras especialidades abarcan diccionarios de datos, diseño de presentaciones e ingeniería de Skills. Orchestration también es una Skill; las instrucciones de Worker son independientes. Las comparaciones conductuales y de resultados siguen sin ejecutarse; las pruebas de ingeniería no demuestran superioridad conductual.

## Inicio

La versión adoptada es **[v0.9.0](https://github.com/icaceresc/ai-work-system/releases/tag/v0.9.0)**. Necesitas Git, Python 3.9 o superior, acceso a este repositorio privado y un agente compatible configurado.

1. Obtén la versión estable: `git clone --branch v0.9.0 https://github.com/icaceresc/ai-work-system.git`
2. Abre el repositorio clonado con tu agente y pídele que instale A.I.W.S. siguiendo [la guía de instalación de v0.9.0](https://github.com/icaceresc/ai-work-system/blob/v0.9.0/INSTALL.md).
3. Revisa su plan y sigue la guía para instalar y verificar. ChatGPT requiere una carga manual; la disponibilidad depende del agente y sus capacidades.

Clonar no instala AIWS. Revisa la guía de migración antes de actualizar una instalación existente.

## Documentación

[Orchestration](skills/aiws-orchestration/SKILL.md) · [Skills](skills/) · [AIWS Worker](worker/aiws-worker.md) · [Ejemplo de Environment Adapter](worker/environment_adapter.example.md) · [Distribuciones](distribution/README.md) · [Historia y límites de la misión](project/plans/aiws-090-human-driven-evolution.md) · [Licencia MIT](LICENSE)
