# JP-AIWS-084 continuación 2026-11-12: revisión independiente dirigida (A0)

**Resultado global: GO para revisión humana, con restricciones.**
- **NO GO para integrar o publicar** mientras sigan abiertos los puntos de §6.
- La descubribilidad **no está establecida**: ni PASS ni FAIL.
- El experimento conductual de Data Analysis sigue en NOT READY y está fuera de esta revisión.

| Componente | Dictamen |
|---|---|
| SVG y README | **GO condicionado**: alinear la semántica del SVG con su fuente Mermaid antes de integrar |
| DLC Diagram Design (prueba local) | **GO** como uso externo puntual auditado; no canónico |
| Pruebas | **GO** |
| Validador `quick_validate.py` | **GO** (declarado) |
| Descubribilidad | **Insuficiente**; no puede declararse PASS |
| Seguridad y límites | **GO con incidentes a registrar** |

**Rol.** Soy revisor independiente, no autor.

**Notación.** **[H]** = hecho verificado por mí en esta sesión. **[D]** = declarado por otro worker o por el plan, sin verificar. **[I]** = inferencia.

## 0. Sesión y acciones

| Campo | Valor |
|---|---|
| Proveedor | Anthropic, vía Claude Code dentro de Orca |
| Modelo | Opus 5.5 (`claude-opus-5-5`), según el contexto del sistema |
| Esfuerzo | Desconocido: la sesión no lo expone |
| Permisos | Modo "auto", indicado antes en esta sesión; no se reconfirmó |
| Cuota | Desconocida |
| `TEMP`/`TMP` | `scratch/temp` |

**Ejecuté:**
- `git diff 964ce6f` y lecturas.
- Parseo XML y escaneo del SVG con Python 3.9.13 `-I -B`.
- `verify_geometry.py` sobre `assets/aiws-architecture.svg` y `self_check.py --offline` sobre `scratch/aiws-architecture-dd.html`.
  - Son scripts del DLC auditado, en el commit verificado y solo con stdlib.
  - Comprobé por grep que no escriben archivos, no lanzan procesos y no usan red.
- `tools/verify_plugin_packages.py` y `git diff --check 964ce6f`.
- Decodificación de los logs de `scratch/test-area/logs`.
- Lectura del log de OpenCode.

**Escribí:** solo este informe.

**No hice:** red, instalaciones, renders con navegador, benchmarks ni commits.

## 1. Diff frente a `964ce6f` [H]

- `README.md`: se agrega `![…](assets/aiws-architecture.svg)` y el bloque Mermaid de arquitectura pasa a `<details><summary>Editable Mermaid source</summary>`.
- El Mission Flow en Mermaid queda intacto.
- `assets/aiws-architecture.svg` es nuevo y **no está rastreado**, aunque tampoco está ignorado. Si no se agrega al commit, la imagen del README queda rota.
- `project/plans/aiws-084-core-evolution.md` recibe la sección de continuación.
- No hay cambios en código, Skills, distribuciones ni Worker Core.
- `verify_plugin_packages` → PASS. `git diff --check` → PASS.
- [I] Las pruebas que se corrieron sobre `964ce6f` siguen siendo válidas para este diff, porque el diff no toca nada que esas pruebas consuman.

## 2. SVG de arquitectura: GO condicionado

### Verificado [H]

- `assets/aiws-architecture.svg` (12.877 bytes) es byte-idéntico a `scratch/aiws-architecture-dd.svg`, y sus textos coinciden con `scratch/aiws-architecture-dd.html`.
- **Autocontenido:**
  - 0 coincidencias de `<script`, `foreignObject`, `on…=`, `@import`, `@font-face`, Google Fonts o `<image`;
  - el único URL es el namespace `http://www.w3.org/2000/svg`;
  - las referencias `url(#…)` son internas;
  - las fuentes son pilas del sistema (`system-ui`, `Georgia`, `ui-monospace`/`Consolas`).
- `role="img"`, `<title>` y `<desc>` están presentes.
- `viewBox 0 0 960 600` sin ancho fijo, así que escala al contenedor.
- `verify_geometry.py` → "0 finding(s)". `self_check.py --offline` → OK.
- **Revisión visual:** inspeccioné `scratch/aiws-architecture-dd-final.png`, combinado con la geometría y las etiquetas del SVG. No rendericé el SVG final (habría requerido un navegador).
  - El PNG es anterior a los últimos cambios de etiquetas: muestra "EXTENDS" en la arista Orchestration→DLC, que el SVG final cambió a "MAY USE".

### Semántica [H]

- **Correcto:**
  - Human arriba, con autoridad material y una flecha de acento hacia Orchestration;
  - Orchestration "DELEGATES" a Workers;
  - Canonical Skills "ADVISES" a Orchestration y a Workers, con "incl. skill-engineering (candidate)";
  - DLC con borde punteado y "optional add-ons";
  - Worker Core + Environment Adapter abajo, con "transversal foundation, not a mandatory phase", y relacionado solo mediante "Workers → GUIDED BY".
- Ya no aparece la relación "built on" que se objetó antes. Es claramente más compacto y legible que el render Mermaid largo.

### Hallazgos

| ID | Severidad | Hallazgo | Evidencia |
|---|---|---|---|
| **G1** | **Media** | **El SVG y su "Editable Mermaid source" no dicen lo mismo sobre DLC.** SVG: Orchestration → "MAY USE" → DLC y DLC → "ASSISTS" → Workers, sin relación DLC–Skills. Mermaid: `DLC -.->|extends| AIWS`, `DLC -.->|extends| CS` y `W -.->|may use| DLC`. Cambia el sentido de la relación con Workers y desaparece "extends Canonical Skills", que la viñeta del README sí afirma ("can extend the methodology"). Una "fuente editable" que no reproduce la vista publicada induce a divergencias. **Alinear antes de integrar**, o renombrar el bloque a "Mermaid alternative (not source of the image)" | [H] SVG líneas 41 y 51 más etiquetas; README |
| G2 | Baja-media | **El texto accesible exagera.** `<desc>` dice "…all guided by the transversal Worker Core and Environment Adapter foundation". Contradice el propio dibujo (solo Workers) y los hechos de distribución (las Skills se empaquetan sin Worker Core). Es la objeción "built on" en texto accesible. GitHub usa el `alt` del README, que es correcto, pero el `desc` viaja con el archivo | [H] |
| G3 | Baja | **Fuentes del sistema.** El ancho real del texto depende del sistema operativo del lector (Cascadia o Consolas en Windows; otras en macOS o Linux). `verify_geometry` usa métricas estimadas, así que puede haber desbordes en algunas plataformas | [I] |
| G4 | Baja | **Sin variante oscura.** El fondo fijo `#f5f5f5` se ve como un bloque claro en el modo oscuro de GitHub; es legible pero no adaptativo | [H] |
| G5 | Baja | El SVG omite los roles Strategic/Execution y el retorno de evidencia. Es aceptable porque el Mission Flow los muestra | [H] |

### Límites reales en GitHub

- [H] La API de Markdown de GitHub (`scratch/github-readme-render.html`) mantuvo `<img src="assets/aiws-architecture.svg">`, `<details>` y los bloques Mermaid como secciones `data-type="mermaid"`, que GitHub renderiza en el navegador vía `viewscreen.githubusercontent.com`.
- [I] Para un `<img>` relativo, GitHub sirve el SVG como imagen, sin scripts ni recursos externos, que de todos modos no hay. `<style>` y `var()` funcionan en los navegadores modernos, y los `fill` ya están resueltos como atributos.
- **No verificado:** la entrega real del archivo en github.com, porque no está publicado, y el render de Mermaid dentro de `<details>` en la vista final.

## 3. DLC Diagram Design: GO como uso externo auditado, no canónico

- [H] El clon `scratch/diagram-design-audit/repo` está en `f2496acbde9f45ccb55c24d4f75210c8a1355df8` y limpio. Coincide con el plan y con la auditoría.
- [H] Los tres scripts ejecutados usan solo stdlib:
  - `export_svg.py`: `argparse`, `math`, `html`, `re`, `sys`, `xml.etree`, `pathlib`, `typing`;
  - `self_check.py`;
  - `verify_geometry.py`.

  Ninguno contiene `subprocess`, `socket`, `urllib.request`, `eval` ni `exec`. Esto concuerda con la auditoría (`scratch/diagram-design-audit-report.md`, §4).
- [H] La auditoría identificó correctamente el riesgo principal: el §0 de `SKILL.md` y el onboarding escriben en `~/.diagram-design` y en el repo. Ambos fueron excluidos. También se excluyó `export_png.py` (usa Playwright), y se detectó que sin `--system-fonts` se inyecta un `@import` de Google Fonts.
- [H] No aparece ninguna referencia a `diagram-design` en `tools/`, `distribution/`, `deployment/`, `skills/` ni `evals/`: el DLC no entró al catálogo canónico.
- [D] Los datos de mantenimiento y popularidad (estrellas, forks, colaboradores) los declara la auditoría; no los verifiqué.
- Aplicación de Skill Engineering: es una decisión "reutilizar externamente" bien ejecutada (auditar → aislar → usar → no adoptar como dependencia permanente).

## 4. Pruebas: GO

**[H] Logs** (`scratch/test-area/logs`, UTF-16, decodificados):

| Prueba | Resultado |
|---|---|
| Builders ×4 | PASS (OpenAI con zip `53d9ec98…`, igual al hash del worktree) |
| `test_antigravity_distribution.py` original | PASS, incluidas las guardias |
| `test_aiws_setup.py` | 32 tests OK en 3 corridas (83,7 s / 83,5 s / 80,9 s) |
| OpenCode distribution | PASS |
| Paridad de Skills | Los `FAIL:` del log son mensajes esperados de las pruebas negativas |
| Worker-config | OK |
| 6 validadores | PASS |

- [H] El checkout desechable `scratch/test-area/checkout` está en `964ce6f` y limpio.
- `TEMP` en el directorio hermano `scratch/test-area/temp` queda fuera del checkout. Por eso la guardia "fuera del repositorio" del test se ejerce con su semántica original, y los tests no se modificaron. **Esto resuelve los dos fallos anteriores, que eran del entorno.**
- **`PermissionError`:** no se reprodujo en 3 corridas. Su causa sigue desconocida, y en mi corrida previa dentro del worktree apareció 1 de 2 veces. No justificar cambios de producto es correcto; conviene dejarlo como riesgo intermitente conocido.
- **`quick_validate.py`:** [D] devolvió "Skill is valid!" para `skill-engineering` con PyYAML 6.0.3 instalado solo en `scratch/test-area/pyyaml`, descargado de PyPI con `--no-cache-dir`, y SHA-256 registrado.
  - El script se ejecutó desde `~/.codex/skills/.system/skill-creator/`, fuera del worktree; es código del entorno, no auditado aquí.
  - No lo re-ejecuté para no correr código externo.

## 5. Descubribilidad: evidencia insuficiente, no PASS

**Hechos:**
- [H] `scratch/test-area/opencode-test-project/.opencode/skills/` contiene las 7 Skills, con un frontmatter válido para `skill-engineering`. El proyecto tiene su propio `.git`.
- [D, coherente con el log] `opencode run --auto` falló con `FreeUsageLimitError` (HTTP 429) antes de que respondiera el modelo.
- [H, log de OpenCode 2.2.5] Se lanzaron `api --standalone skill.list`, con y sin `directory=`, y `GET /api/skills/list`.
  - `scratch/test-area/openapi.json` contiene "HTTP 404 Not Found".
  - **La respuesta `[]` de `skill.list` no quedó guardada en ningún archivo [H].** Proviene del plan y de la transcripción del coordinador [D].

**Juicio [I]:**
- Ningún sondeo tuvo un **control positivo**. El mismo entorno tenía skills conocidas en las rutas observadas:
  - `C:\Users\<user>\.claude\skills` (5 entradas) y `~/.agents/skills`, ambas vigiladas por el servidor;
  - las Skills nativas de Orca, en la configuración.
- Si `skill.list` standalone devuelve `[]` incluso con fuentes que sí contienen Skills, lo más probable es que el sondeo **no enumere Skills en ese modo**. En ese caso `[]` no es diagnóstico: no prueba ausencia de descubrimiento ni presencia.
- El 429 impidió la prueba conductual.

**Conclusión:**
- La descubribilidad en vivo de `skill-engineering` **no está establecida**.
- Pertenecer al paquete y estar extraída en `.opencode/skills` es lo único verificado.
- El plan lo describe correctamente ("remain unproven, not PASS").
- No se puede afirmar ni que se descubre ni que no se descubre.

## 6. Seguridad y límites: incidentes a registrar

| ID | Severidad | Hallazgo | Evidencia |
|---|---|---|---|
| **K1** | **Media** | **Render remoto del README.** Se envió el README completo a la API de Markdown de GitHub (`scratch/github-markdown-request.json`: `text`, `mode: gfm`, `context: icaceresc/ai-work-system`). La continuación dice "No … remote rendering", y el plan afirma "no remote diagram-rendering service was used". La redacción es técnicamente acotada a diagramas, pero es una **transmisión externa y un render remoto** no listados como autorizados. Es documentación del propio repositorio. **Registrar como incidente**, no como verificación neutra | [H] |
| **K2** | **Media** | **El aislamiento de OpenCode fue incompleto.** Con `USERPROFILE` redirigido, el servidor igual vigiló `C:\Users\<user>\.claude\skills` y `C:\Users\<user>\.agents\skills`, y enumeró `C:\`, `C:\Users` y `C:\ProgramData`. También recibió la configuración inyectada por Orca. El informe de descubrimiento afirma "No se accedió a … configuraciones reales de HOME", y el log lo contradice al menos para las lecturas. No hay evidencia de escrituras fuera de `scratch`, pero tampoco es auditable | [H] líneas 8–60 de `opencode-home/.local/share/opencode/log/opencode.log` |
| K3 | Baja-media | **Sesión con auto-aprobación.** `opencode run --auto` envió un prompt al proveedor gratuito de opencode.ai. Si no hubiera ocurrido el 429, la sesión habría podido ejecutar herramientas sin confirmación con lectura sobre el home real (ver K2) | [H] log |
| K4 | Baja | Red e instalación de PyYAML dentro de `scratch`. Estaban autorizadas ("controlled dependencies") y se divulgaron | [D] |
| K5 | Baja | Ejecución de `quick_validate.py` desde `~/.codex`, fuera del worktree, sin auditoría registrada | [D] |
| K6 | Informativo | Los incidentes previos (`mermaid.ink`, `TEMP` por defecto, `mmdc` en caché) siguen documentados en el plan. No aparecen nuevos renders de Mermaid | [H] plan |

## 7. Restricciones para pasar a integración (no release)

1. G1: alinear las relaciones DLC del SVG con el Mermaid (o al revés), o dejar de llamar "Editable Mermaid source" a un bloque que no es la fuente de la imagen.
2. G2: corregir el `<desc>` del SVG ("all guided by…").
3. Agregar `assets/aiws-architecture.svg` al cambio rastreado.
4. Registrar K1 y K2 en el plan como incidentes, y corregir la afirmación del informe de descubrimiento sobre el HOME real.
5. Mantener la descubribilidad como "no establecida". Una prueba válida futura necesita un control positivo en el mismo modo y un proveedor disponible. **No es una nueva ronda autorizada aquí.**
6. Antes de cualquier release, verificar la entrega real del SVG y de Mermaid en github.com tras un push autorizado por el Human.

**No se declara READY.** La integración, la publicación y la release corresponden al Human.
