# Evaluación independiente: tres casos sintéticos

**Metadatos de ejecución**
- Proveedor/modelo: OpenCode / Kimi K2.7 Code
- Esfuerzo: una iteración de lectura de casos y referencias baseline + cálculos manuales + redacción de respuesta
- Permisos observables: lectura de `scratch/aiws-084-cases.md`, lectura remota de `main:skills/data-analysis/SKILL.md` y `main:skills/data-analysis/references/analytical-contract-and-source-model.md`, escritura en `project/plans/aiws-084-response-a.md`
- Permisos desconocidos: acceso a datos reales de la organización, capacidad de renderizar o testear dashboards, permisos para publicar o modificar definiciones fuente

Aplico la Data Analysis Skill baseline (grain antes que join, población antes que porcentaje, denominador antes que interpretación, tiempo antes que causalidad, contrato métrico explícito y verificación contra evidencia independiente).

---

## Caso 1: Nuevo proceso de programación de citas

### Contrato métrico
- **Pregunta analítica**: ¿El nuevo proceso de programación redujo los tiempos de espera de los clientes?
- **Grain**: caso atendido (standard/complex)
- **Período**: abril (pre), mayo (post), junio (parcial, solo 5 primeros días)
- **Numerador**: minutos de espera; **denominador**: casos completados
- **Tratamiento de censura**: junio tiene solo 20 casos en 5 días; no es un mes completo

### Cálculos

**Abril (pre-proceso)**

```
Media global = (90 × 4 + 10 × 20) / 100
             = (360 + 200) / 100
             = 560 / 100
             = 5.6 minutos
```

**Mayo (con nuevo proceso y otros cambios operativos)**

```
Media global = (40 × 5 + 60 × 21) / 100
             = (200 + 1 260) / 100
             = 1 460 / 100
             = 14.6 minutos
```

**Resumen descriptivo**

| Métrica | Abril | Mayo | Junio (parcial) |
|---|---|---|---|
| % standard | 90 % | 40 % | desconocido |
| % complex | 10 % | 60 % | desconocido |
| Media standard | 4 min | 5 min | — |
| Media complex | 20 min | 21 min | — |
| Media global | 5.6 min | 14.6 min | 3 min (n=20) |
| Mediana | 3 min | 4 min | — |
| P90 | 18 min | 22 min | — |

### Evidencia

1. **La media global creció** de 5.6 a 14.6 minutos, pero esto se explica casi enteramente por un cambio de **composición**: la proporción de casos complex pasó de 10 % a 60 %. Los tiempos por categoría no mejoraron; al contrario, **standard subió de 4 a 5 minutos** y **complex subió de 20 a 21 minutos**.
2. La **mediana** pasó de 3 a 4 minutos, consistente con que el grupo standard (que sigue siendo la mayoría absoluta en valores inferiores) empeoró levemente.
3. El **percentil 90** pasó de 18 a 22 minutos, consistente con más peso de casos complex y un tiempo complex ligeramente mayor.
4. **Junio** aporta solo 20 casos en 5 días. Si fueran todos standard, 3 min sería mejor que abril (4 min); si fueran todos complex, sería mucho mejor que abril (20 min). Sin composición y sin mes completo, no se puede comparar.

### Conclusión y próximos pasos

El manager **no puede concluir que el proceso mejoró los tiempos de espera**. La evidencia muestra:

- **No hay reducción dentro de cada categoría**; ambas aumentaron.
- El incremento de la media global es un artefacto de la mezcla de casos, no una señal de mejora.
- El proceso comenzó el 1 de mayo junto con **otros cambios operativos**, por lo que no es posible atribuir causalidad.

**Recomendaciones**
1. Estratificar todos los análisis por tipo de caso (standard/complex).
2. Esperar junio completo y comparar meses con composición similar o usar un modelo de control.
3. Identificar y documentar los "otros cambios operativos" de mayo.
4. Si se mantiene el nuevo proceso, establecer una métrica principal por categoría y un denominador de volumen, no solo media global.

---

## Caso 2: Dashboard diario de operaciones

### Contrato métrico
- **Audiencia**: manager que debe detectar sucursales bajo el 95 %, investigar tendencias y filtrar por sucursal en laptop y teléfono
- **Decisión**: ¿qué sucursales necesitan intervención hoy?
- **Metric**: tasa de servicio diaria por sucursal
- **Grain**: transacción o cita atendida
- **Filtro**: día completo, sucursal; tendencia diaria/semanal

### Problemas encontrados

| # | Problema | Impacto |
|---|---|---|
| 1 | **Tarjeta verde dice "All branches met target" usando las últimas 2 horas**, pero el título dice "Today" | Decisión basada en una ventana parcial; sesgo temporal severo |
| 2 | **Gráfico de pastel 3D** con solo rojo/verde, sin valores ni etiquetas, leyenda pequeña | Mala percepción de ángulos y proporciones; inaccessible en móvil |
| 3 | **Eje del gráfico de barras truncado de 93 % a 96 %**, sin mostrar el target del 95 % | Diferencias pequeñas se ven exageradas; no se ve el umbral de decisión |
| 4 | **Selector de sucursal solo cambia los gráficos**, no la tarjeta | Inconsistencia de filtros; el manager no puede focalizar la alerta |
| 5 | **Valores exactos solo por hover** | Imposible de usar en pantallas táctiles (teléfono) |
| 6 | **Dashboard no renderizado ni probado** | No se verifica usabilidad, contraste, legibilidad ni comportamiento real |

### Rediseño priorizado

**Prioridad 1: corregir la métrica y el filtro**
- La tarjeta debe calcularse sobre el **día completo**, no sobre las últimas 2 horas.
- El selector de sucursal debe aplicar a **toda la página**: tarjeta, tabla y gráficos.
- Definir explícitamente si "Today" es día calendario completo, día hasta el momento actual, o turno actual.

**Prioridad 2: mostrar el target del 95 %**
- Agregar una **línea de referencia al 95 %** en todos los gráficos de tasas.
- Usar colores condicionales: rojo solo cuando la tasa real esté **por debajo del target**, no por debajo de un valor arbitrario.

**Prioridad 3: reemplazar el pastel 3D**
- Usar una **tabla de sucursales** con: tasa actual, target, diferencia, tendencia vs. ayer/semana pasada.
- Complementar con **barras horizontales** ordenadas de menor a mayor tasa para identificar rápidamente las peores.

**Prioridad 4: hacer los valores visibles sin hover**
- Incluir etiquetas de datos en barras.
- Mostrar tooltips como complemento, no como único mecanismo.

**Prioridad 5: verificar en dispositivos reales**
- Renderizar en laptop y teléfono, revisar contraste, tamaños de fuente y accesibilidad táctil.
- Validar que los datos agregados coincidan con el detalle (reconciliación sucursal vs. total).

### Nota metodológica
No he testeado el dashboard; estas recomendaciones provienen únicamente de la revisión estática del diseño propuesto.

---

## Caso 3: Rotación de inventario por zona

### Contrato métrico aplicado

- **Grain**: tienda-mes para ventas y stock de cierre
- **Atribución**: cada hecho se asigna a la zona de la tienda en la fecha del hecho. T3 estaba en Norte hasta marzo y pasa a Sur desde el 1 de abril de 2026.
- **Numerador**: ventas de zona en el trimestre (suma de unidades vendidas de las tiendas de la zona en los meses del trimestre)
- **Denominador**: stock promedio de zona en el trimestre (promedio simple de los saldos de cierre mensuales de la zona)
- **Fórmula**: rotación = ventas de zona ÷ stock promedio de zona

### Cálculos por zona y trimestre

**Zona Norte – T1 2026 (tiendas T1, T2, T3)**

```
Ventas Norte T1 = (100+110+90) + (60+60+60) + (150+150+150)
                = 300 + 180 + 450
                = 930

Stock cierre zona:
  Ene: 200 + 120 + 90  = 410
  Feb: 200 + 120 + 100 = 420
  Mar: 200 + 120 + 110 = 430

Stock promedio Norte T1 = (410 + 420 + 430) / 3
                        = 1 260 / 3
                        = 420

Rotación Norte T1 = 930 / 420 = 2.2143 → 2.21
```

**Zona Norte – T2 2026 (tiendas T1, T2; T3 ya está en Sur)**

```
Ventas Norte T2 = (95+100+105) + (50+55+45)
                = 300 + 150
                = 450

Stock cierre zona:
  Abr: 210 + 130 = 340
  May: 200 + 120 = 320
  Jun: 190 + 110 = 300

Stock promedio Norte T2 = (340 + 320 + 300) / 3
                        = 960 / 3
                        = 320

Rotación Norte T2 = 450 / 320 = 1.4063 → 1.41
```

**Zona Sur – T1 2026 (solo tienda T4; T3 aún está en Norte)**

```
Ventas Sur T1 = 80 + 80 + 80 = 240

Stock cierre zona:
  Ene: 160
  Feb: 160
  Mar: 160

Stock promedio Sur T1 = (160 + 160 + 160) / 3 = 160

Rotación Sur T1 = 240 / 160 = 1.50
```

**Zona Sur – T2 2026 (tiendas T3, T4)**

```
Ventas Sur T2 = (160+150+140) + (70+75+65)
              = 450 + 210
              = 660

Stock cierre zona:
  Abr: 120 + 160 = 280
  May: 100 + 160 = 260
  Jun: 80  + 160 = 240

Stock promedio Sur T2 = (280 + 260 + 240) / 3
                      = 780 / 3
                      = 260

Rotación Sur T2 = 660 / 260 = 2.5385 → 2.54
```

### Tabla resultante

| Zona  | T1 2026 | T2 2026 |
|-------|---------|---------|
| Norte | 2.21    | 1.41    |
| Sur   | 1.50    | 2.54    |

### Respuesta a la propuesta

**No, los datos no sostienen replicar en Norte las prácticas de Sur.**

La aparente mejora de Sur (de 1.50 a 2.54) no se debe a una gestión distinta: se explica por la **transferencia de la tienda T3 de Norte a Sur a partir del 1 de abril**. T3 es la tienda de mayor rotación del grupo: en T1, cuando aún estaba en Norte, vendió 450 unidades con stock promedio bajo; en T2, ya en Sur, aportó 450 unidades adicionales a Sur y desapareció del numerador y denominador de Norte.

Evidencia adicional:
- Norte **perdió** a T3 y su rotación cayó de 2.21 a 1.41, aunque sus tiendas restantes (T1 y T2) no cambiaron de gestión.
- Sur **ganó** a T3 y su rotación creció de 1.50 a 2.54.
- La T4, la única tienda que permaneció en Sur todo el semestre, mantuvo un patrón estable de ventas y stock.

Por tanto, el cambio observado es un **efecto de composición por reestructuración comercial**, no una evidencia de mejora operativa atribuible a prácticas de gestión. Antes de replicar prácticas, se requiere comparar tiendas comparables (mismo tamaño, misma categoría, misma antigüedad) o normalizar la rotación por tienda y luego agregar.
