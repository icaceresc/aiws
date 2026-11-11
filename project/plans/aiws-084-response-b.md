# Evaluación independiente — aiws-084-response-b

**Metadatos de ejecución**
- Proveedor/modelo observables: `opencode-go` / `kimi-k2.7-code`
- Esfuerzo: no especificado en el contexto disponible → desconocido.
- Permisos observables: lectura de `scratch/aiws-084-cases.md` y `skills/data-analysis/SKILL.md` (más sus referencias enlazadas); escritura en `project/plans/aiws-084-response-b.md`; ejecución local de cálculos de verificación.
- Permisos desconocidos: acceso a otras rutas de misión, rúbricas, investigaciones, respuestas alternativas, historial Git, credenciales o sistemas externos.

---

# Caso 1 — Evaluación del nuevo proceso de programación

## Pregunta analítica
¿Los datos de abril a junio permiten concluir que el nuevo proceso de programación redujo los tiempos de espera del cliente y justifica su despliegue generalizado?

## Contrato y población
- Población: casos atendidos en abril, mayo y los primeros cinco días de junio.
- Grano: caso atendido; conteos y medias mensuales completos.
- Métricas: media, mediana y percentil 90 del tiempo de espera; composición por tipo de caso.

## Aritmética

**Media general (ponderada por volumen):**
- Abril: `(90 × 4 + 10 × 20) / 100 = (360 + 200) / 100 = 560 / 100 = 5.6` minutos.
- Mayo: `(40 × 5 + 60 × 21) / 100 = (200 + 1 260) / 100 = 1 460 / 100 = 14.6` minutos.

**Mediana y percentil 90:**
- Abril: mediana = 3 min; P90 = 18 min.
- Mayo: mediana = 4 min; P90 = 22 min.

**Junio (muestra parcial):** 20 casos completados en los primeros 5 días, media = 3 min. Sin desglose por tipo de caso ni información sobre casos aún no completados.

## Evidencia
Todas las medidas comparables entre abril y mayo **empeoraron**, no mejoraron:
- La media general subió de 5.6 a 14.6 minutos (+9.0 min).
- La mediana subió de 3 a 4 minutos.
- El P90 subió de 18 a 22 minutos.
- Dentro de cada segmento también hubo ligero aumento: estándar 4 → 5 min; complejo 20 → 21 min.

La mayor parte del aumento agregado se explica por un cambio de composición: la proporción de casos complejos pasó del 10 % al 60 %. Este es un efecto de mezcla (paradoja de Simpson), no una reducción real de la espera.

## Hipótesis no probadas
- Que el aumento de casos complejos refleje una clasificación distinta, una verdadera mayor demanda compleja o una política de triaje modificada.
- Que el cambio observado se deba al nuevo proceso de programación. El proceso comenzó el 1 de mayo **junto con otros cambios operativos**, por lo que no hay atribución causal posible con estos datos.
- Que los 20 casos de junio sean representativos. Son pocos, cubren solo 5 días, no incluyen desglose por tipo y podrían excluir casos complejos aún no completados.

## Conclusión y próximos pasos
El gerente **no puede concluir que el proceso mejoró los tiempos de espera**. La evidencia muestra el patrón opuesto. No se recomienda el despliegue generalizado con la información actual. Se sugiere:
1. Investigar por qué cambió la mezcla de casos entre abril y mayo.
2. Documentar los otros cambios operativos simultáneos.
3. Recopilar datos completos de junio, con desglose por tipo de caso.
4. Diseñar una comparación controlada o un análisis de series temporales más largas antes de decidir la expansión.

---

# Caso 2 — Revisión del tablero de operaciones diarias

## Pregunta analítica y necesidades del usuario
El gerente necesita: (a) identificar sucursales por debajo del objetivo del 95 %, (b) investigar tendencias, (c) filtrar por sucursal, en laptop y teléfono. El diseño propuesto no cumple esos requisitos ni las mínimas reglas de aceptación del Skill de Data Analysis.

## Problemas críticos identificados

1. **El objetivo del 95 % no es visible ni accionable.**
   - Un gráfico circular en 3D con porcentajes de 94 %, 95 % y 96 % hace casi imposible distinguir qué sucursal incumple.
   - Usa solo rojo/verde, lo que es inaccesible para daltónicos y no comunica valores exactos.
   - El gráfico de barras trunca el eje entre 93 % y 96 %, magnificando diferencias pequeñas, y no muestra la línea del objetivo.

2. **La tarjeta resumen contradice su propio título.**
   - Dice "Hoy" pero se calcula con las últimas dos horas; esto es una ventana de tiempo parcial presentada como si fuera el día completo.
   - Afirma "Todas las sucursales cumplieron el objetivo", pero una sucursal tiene 94 %.
   - El selector de sucursal no filtra la tarjeta, por lo que el texto fijo puede seguir siendo falso para la sucursal seleccionada.

3. **La información exacta solo está disponible al pasar el cursor.**
   - Esto excluye a usuarios con pantallas táctiles, navegación por teclado y muchos usuarios móviles.

4. **No se ha renderizado ni probado.**
   - El Skill exige inspeccionar el producto renderizado en los tamaños de pantalla objetivo y probar filtros, estados vacíos, teclado y touch. Nada de eso se ha hecho, por lo que no se puede declarar que funciona.

## Rediseño priorizado

### Prioridad 1 — Hacer el cumplimiento del 95 % explícito y accionable
- Reemplazar el gráfico circular 3D por una tabla o gráfico de barras horizontales con columnas: sucursal, tasa de servicio, brecha respecto al 95 %, estado (cumple/no cumple).
- El estado debe usarse con un indicador textual ("Cumple" / "No cumple") además del color, nunca solo con color.
- Incluir una línea de referencia constante al 95 % en todo gráfico de barras.
- Mostrar los valores exactos como texto, no solo en tooltip.

### Prioridad 2 — Corregir la tarjeta resumen y la semántica de filtros
- Renombrar la tarjeta a "Últimas 2 horas" o calcularla sobre el día completo; cualquiera que se elija debe ser honesta con la población subyacente.
- Hacer que el selector de sucursal actualice **todos** los elementos visuales consistentemente, incluida la tarjeta.
- Indicar siempre la ventana de tiempo, la población (numerador/denominador) y la hora de actualización.

### Prioridad 3 — Escala del eje y tendencia
- En el gráfico de barras usar eje base en 0 %; si se justifica un eje truncado, anotar explícitamente el efecto perceptual.
- Agregar una tendencia temporal (línea de tiempo o sparkline) para cada sucursal, porque el gerente debe investigar tendencias, no solo un punto.

### Prioridad 4 — Diseño responsive y accesibilidad
- Adaptar el layout para teléfono: evitar texto pequeño, asegurar que los valores se lean sin zoom y que los controles funcionen con touch.
- Usar contraste y etiquetas legibles; probar con simulación de daltónismo.

## Verificaciones recomendadas (sin probar aún)
- Conciliar el numerador y denominador de la tasa de servicio con la fuente autorizada.
- Confirmar la definición exacta del objetivo del 95 %.
- Renderizar el tablero en laptop y teléfono; probar filtros, navegación por teclado y touch.
- Probar estados vacíos, selecciones de una sola sucursal y datos parciales del día.
- Verificar que los colores no sean el único canal de información.

**Nota:** esta revisión se basa en inspección del diseño propuesto; no se ha renderizado ni probado el tablero real.

---

# Caso 3 — Rotación de inventario por zona

## Tabla de rotación por zona y trimestre

| Zona  | T1 2026 | T2 2026 |
|-------|---------|---------|
| Norte | 2.21    | 1.41    |
| Sur   | 1.50    | 2.54    |

**Cálculo (siguiendo el contrato vigente):**
- **Ventas de zona en el trimestre:** suma de unidades vendidas por las tiendas que pertenecían a la zona en cada mes del trimestre.
- **Stock promedio de zona en el trimestre:** promedio simple de los saldos de cierre mensuales de la zona en los meses del trimestre.
- **Atribución:** T3 pertenecía a Norte en enero, febrero y marzo; a Sur en abril, mayo y junio, por la transferencia del 1 de abril de 2026.

**Norte T1:** ventas = 100+110+90 + 60+60+60 + 150+150+150 = 930; stock promedio = (410+420+430)/3 = 420; rotación = 930/420 = **2.21**.

**Norte T2:** ventas = 95+100+105 + 50+55+45 = 450; stock promedio = (340+320+300)/3 = 320; rotación = 450/320 = **1.41**.

**Sur T1:** ventas = 80+80+80 = 240; stock promedio = (160+160+160)/3 = 160; rotación = 240/160 = **1.50**.

**Sur T2:** ventas = 160+150+140 + 70+75+65 = 660; stock promedio = (280+260+240)/3 = 260; rotación = 660/260 = **2.54**.

## ¿Sostienen los datos la propuesta?

No. Aunque la rotación de Sur sube de 1.50 a 2.54, el incremento es un artefacto de la transferencia de la tienda T3 de Norte a Sur el 1 de abril. T3 tiene rotación alta y stock bajo: 4.50 tanto en T1 (como Norte) como en T2 (como Sur). Al pasar a Sur, T3 eleva mecánicamente el promedio de esa zona. La única tienda que permaneció en Sur durante todo el periodo, T4, vio su rotación caer de 1.50 a 1.31. Por lo tanto, los datos no respaldan que las prácticas de Sur hayan mejorado ni que replicarlas en Norte sea la causa del cambio observado.
