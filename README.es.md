# A.I.W.S.

**Guiado por personas. Potenciado por IA.**

Una forma portable de trabajar con IA: las personas marcan el rumbo y conservan la autoridad; los agentes ayudan a convertir ideas en trabajo delimitado y verificable.

**Más señal. Menos ruido.**

**Hazlo existir. Haz que funcione. Hazlo mejor.**

Rigor sin burocracia · Autonomía sin irresponsabilidad · Excelencia sin perfección

[Inicio](#inicio) · [Versión estable v0.8.3](https://github.com/icaceresc/ai-work-system/releases/tag/v0.8.3) · [Documentación](#documentación)

[<img src="assets/flags/gb.svg" alt="English" width="100">](README.md) · [<img src="assets/flags/py.svg" alt="Español" width="100">](README.es.md) · [<img src="assets/flags/de.svg" alt="Deutsch" width="100">](README.de.md) · [<img src="assets/flags/jp.svg" alt="日本語" width="100">](README.ja.md)

## Cómo funciona

La **persona** define el objetivo y los límites, toma las decisiones importantes y acepta el resultado.

**AIWS Orchestration** ayuda a definir y coordinar el trabajo, revisa la evidencia y puede trabajar directamente o delegar. **AIWS Worker** orienta al agente que realiza una tarea delimitada e informa sus resultados; una persona también puede trabajar directamente con un Worker. Las **Skills** aportan métodos para distintos tipos de trabajo. Orca es opcional.

![Arquitectura: la persona dirige el trabajo; Orchestration, Workers, Skills y extensiones opcionales lo apoyan.](assets/aiws-architecture.svg)

1 Persona · 2 AIWS Orchestration · 3 Skills · 4 AIWS Worker · 5 extensiones opcionales · 6 Environment Adapter

## Flujo de misión

Un agente puede coordinar y trabajar directamente o delegar tareas delimitadas. Una persona también puede trabajar directamente con un Worker.

![Flujo de misión: la persona define el objetivo; Orchestration delega o trabaja directamente, verifica evidencia y entrega resultados. La persona también puede trabajar directamente con un Worker.](assets/mission-flow.svg)

1 Persona · 2 Orchestration · 3 Worker · 4 trabajo directo · 5 Orchestration verifica

## Áreas de especialidad

La candidata 0.9 apunta a dos tríadas complementarias:

| Datos | Tecnología |
| --- | --- |
| Ingeniería de datos: pipelines de datos confiables | [Desarrollo](skills/aiws-development/SKILL.md) (`aiws-development`): creación y revisión de software |
| Análisis de datos: comprender y comunicar los datos | [Infraestructura](skills/aiws-infrastructure/SKILL.md) (`aiws-infrastructure`): sistemas, operaciones y confiabilidad |
| Ciencia de datos: estadística, experimentos y modelos predictivos | [Ciberseguridad](skills/aiws-cybersecurity/SKILL.md) (`aiws-cybersecurity`): seguridad defensiva y validación |

Otras especialidades abarcan diccionarios de datos, diseño de presentaciones e ingeniería de Skills. Orchestration también es una Skill; las instrucciones de Worker son independientes. Estas son capacidades previstas para la candidata, aún en implementación y verificación. En este checkout, Ciencia de datos se llama `data-science`; la versión estable tiene sus propios nombres y contenidos.

## Inicio

La versión estable publicada es **[v0.8.3](https://github.com/icaceresc/ai-work-system/releases/tag/v0.8.3)**. Necesitas Git, Python 3.9 o superior, acceso a este repositorio privado y un agente compatible configurado.

1. Obtén la versión estable: `git clone --branch v0.8.3 https://github.com/icaceresc/ai-work-system.git`
2. Abre el repositorio clonado con tu agente y pídele que instale A.I.W.S. siguiendo [la guía de instalación de v0.8.3](https://github.com/icaceresc/ai-work-system/blob/v0.8.3/INSTALL.md).
3. Revisa su plan y sigue la guía para instalar y verificar. ChatGPT requiere una carga manual; la disponibilidad depende del agente y sus capacidades.

Clonar no instala AIWS. Esta página describe la candidata 0.9 aún no publicada; instalar v0.8.3 no instala esa candidata.

## Documentación

[Orchestration](skills/aiws-orchestration/SKILL.md) · [Skills](skills/) · [AIWS Worker](worker/aiws-worker.md) · [Ejemplo de Environment Adapter](worker/environment_adapter.example.md) · [Distribuciones](distribution/README.md) · [Plan y límites de la candidata](project/plans/aiws-090-human-driven-evolution.md) · [Licencia MIT](LICENSE)
