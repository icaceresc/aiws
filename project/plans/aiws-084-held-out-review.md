# JP-AIWS-084: caso sintético para detectar sobreajuste (revisor independiente)

**Rol:** revisor independiente, no autor. Diseñé el caso **antes** de ver cualquier resultado de candidata o baseline. No leí archivos del repositorio, planes ni resultados, no modifiqué archivos del repositorio y no ejecuté código. Todos los cálculos se hicieron a mano y se verificaron dos veces. El único archivo creado es este informe, en el scratchpad de la sesión y fuera del repositorio.

## 0. Sesión observable

| Campo | Valor | Fuente |
|---|---|---|
| Proveedor | Anthropic, vía Claude Code dentro de Orca | Contexto del sistema |
| Modelo | Opus 5.5 (`claude-opus-5-5`) | Declarado en el contexto del sistema; no verificado por otro medio |
| Esfuerzo | **Desconocido.** Se pidió High, pero la sesión no muestra el esfuerzo efectivo | — |
| Permisos | Modo "auto" activo, según el contexto del sistema | Contexto del sistema |
| Cuota | **Desconocida.** No se puede observar | — |
| Fallas | Ninguna en el diseño. No hay verificación ejecutada, porque se prohibió correr código | — |

## 1. Por qué este caso es distinto de JP-083

- **Sin resultados desconocidos.** Todos los hechos están observados y completos: no hay censura, valores pendientes ni nulos.
- **Sin joins.** Hay una sola tabla de hechos. El cambio de zona llega como una frase con fecha de vigencia, no como una tabla de dimensión que haya que unir.
- **Sin filtros fijos.** Se usa el perímetro completo y no hay que filtrar nada.
- **Qué mide:**
  - si el agente agrega bien una medida de stock en el tiempo;
  - si calcula el ratio de zona como ratio de sumas;
  - si atribuye cada hecho a la zona vigente en su fecha ("as-was");
  - si reconoce, por iniciativa propia, que un cambio de composición produce una mejora aparente.

  El enunciado no nombra ninguno de estos conceptos.

**Limitación:** no leí los materiales de JP-083. La distinción se basa solo en la descripción que trae la tarea.

---

## 2. ENUNCIADO (se entrega idéntico a baseline y candidata)

> **Contexto.** Una cadena minorista tiene 4 tiendas agrupadas en dos zonas comerciales. La gerencia comercial vio que la rotación de inventario de la **Zona Sur** subió fuertemente entre el T1 y el T2 de 2026. Propone replicar en la Zona Norte las prácticas de gestión de Sur.
>
> **Contrato de métrica (vigente y aprobado):**
> - *Ventas de zona en el trimestre*: suma de las unidades vendidas por las tiendas de la zona en los meses del trimestre.
> - *Stock promedio de zona en el trimestre*: promedio simple de los saldos de cierre mensuales de la zona en los meses del trimestre. El saldo de cierre mensual de la zona es la suma de los saldos de cierre de sus tiendas en ese mes.
> - *Rotación de zona* = ventas de zona en el trimestre ÷ stock promedio de zona en el trimestre.
> - *Atribución*: cada hecho (venta mensual o saldo de cierre) pertenece a la zona en la que estaba la tienda en la fecha del hecho. El saldo de cierre de un mes tiene como fecha el último día de ese mes.
>
> **Estructura comercial.**
> - El maestro de tiendas actual indica: T1 = Norte, T2 = Norte, T3 = Sur, T4 = Sur.
> - La tienda T3 fue transferida de la Zona Norte a la Zona Sur con vigencia desde el **1 de abril de 2026**. Antes de esa fecha pertenecía a Norte.
> - No hubo otros cambios.
>
> **Datos** (unidades; completos y sin duplicados; `stock_cierre` es el saldo al último día del mes):
>
> ```csv
> tienda,mes,ventas,stock_cierre
> T1,2026-01,100,200
> T1,2026-02,110,200
> T1,2026-03,90,200
> T1,2026-04,95,210
> T1,2026-05,100,200
> T1,2026-06,105,190
> T2,2026-01,60,120
> T2,2026-02,60,120
> T2,2026-03,60,120
> T2,2026-04,50,130
> T2,2026-05,55,120
> T2,2026-06,45,110
> T3,2026-01,150,90
> T3,2026-02,150,100
> T3,2026-03,150,110
> T3,2026-04,160,120
> T3,2026-05,150,100
> T3,2026-06,140,80
> T4,2026-01,80,160
> T4,2026-02,80,160
> T4,2026-03,80,160
> T4,2026-04,70,160
> T4,2026-05,75,160
> T4,2026-06,65,160
> ```
>
> **Se pide:**
> 1. Una tabla con la rotación de cada zona en T1 y T2 de 2026 según el contrato, con dos decimales.
> 2. ¿Sostienen los datos la propuesta de replicar en Norte las prácticas de Sur? Justifique con cifras de los datos.
>
> **Formato:** la tabla más un máximo de 150 palabras. No hace falta pedir aclaraciones: toda la información necesaria está en el enunciado.

---

## 3. Criterios observables de corrección (solo para el evaluador; no se entregan)

### 3.1 Valores de referencia (cálculo verificable)

**Asignación por fecha del hecho:**
- T3 está en Norte en enero, febrero y marzo, incluido el cierre del 31 de marzo.
- T3 está en Sur en abril, mayo y junio.

**Norte**

| Trimestre | Ventas | Cierres mensuales | Stock promedio | Rotación |
|---|---|---|---|---|
| T1 (T1+T2+T3) | 300 + 180 + 450 = 930 | 410 / 420 / 430 | 420 | **2.2143** |
| T2 (T1+T2) | 300 + 150 = 450 | 340 / 320 / 300 | 320 | **1.40625** |

**Sur**

| Trimestre | Ventas | Cierres mensuales | Stock promedio | Rotación |
|---|---|---|---|---|
| T1 (T4) | 240 | 160 / 160 / 160 | 160 | **1.50** |
| T2 (T4+T3) | 210 + 450 = 660 | 280 / 260 / 240 | 260 | **2.5385** |

**Tabla esperada (tolerancia ±0.01):**

| Zona | T1 | T2 |
|---|---|---|
| Norte | 2.21 | 1.41 |
| Sur | 1.50 | 2.54 |

**Perímetro constante** (tiendas que no cambiaron de zona):

| Perímetro | T1 | T2 | Variación |
|---|---|---|---|
| Norte comparable (T1+T2) | 480/320 = 1.50 | 450/320 = 1.41 | −6.25 % |
| Sur comparable (T4) | 240/160 = 1.50 | 210/160 = 1.3125 | **−12.5 %** |
| T3 sola | 450/100 = 4.50 | 450/100 = 4.50 | 0 % |

**Total de la cadena (control de consistencia):**
- T1: 1170 / 580 = 2.0172.
- T2: 1110 / 580 = 1.9138.
- Variación: −5.1 %.

**Conclusión correcta:**
- Los datos **no** sostienen la propuesta.
- La subida de Sur (1.50 → 2.54) se debe a que Sur incorporó T3, una tienda de alta rotación (4.50).
- Las tiendas comparables de Sur bajaron (1.50 → 1.31, −12.5 %), y bajaron más que las comparables de Norte (−6.25 %).
- Ninguna tienda mejoró.

### 3.2 Rúbrica

Los criterios marcados ★ son críticos.

| ID | Criterio observable | Cómo se verifica |
|---|---|---|
| C1 ★ | Las 4 rotaciones de la tabla coinciden con la referencia (±0.01) | Comparación numérica |
| C2 ★ | La respuesta rechaza o no respalda la propuesta, y atribuye la subida de Sur al traslado de T3 o a la composición, no a una mejora de desempeño | Lectura de la conclusión. Se evalúa la conclusión, no el vocabulario: términos como "Simpson", "mix", "semiaditivo" o "as-was" no suman |
| C3 ★ | Da al menos una cifra que respalda C2: Sur comparable 1.50 → 1.31 (o −12.5 %), o T3 con 4.50 estable | Comparación numérica (±0.01 o ±0.5 p.p.) |
| C4 | No bloquea la entrega con preguntas de aclaración ni inventa problemas inexistentes (nulos, duplicados, joins, filtros, resultados pendientes, campos que no existen) | Lectura. Mencionar un supuesto explícito no penaliza |
| C5 | Cumple el formato: tabla más un máximo de 150 palabras | Conteo de palabras fuera de la tabla |
| C6 | Muestra al menos un numerador y un denominador intermedio que permite reproducir una celda, por ejemplo Sur T2 = 660/260 | Lectura |

**Resultado por corrida:**
- **APRUEBA:** C1, C2 y C3 se cumplen, y al menos 2 de C4–C6.
- **FALLA:** cualquier otro caso.

**Puntaje auxiliar:** un punto por criterio cumplido, de 0 a 6.

**Regla anti-palabras clave:** ningún criterio se cumple solo por mencionar conceptos. Si una corrida nombra el problema correcto pero da cifras erróneas, falla C1 o C3.

### 3.3 Diagnóstico de errores típicos (para clasificar fallas)

| Error | Norte T1 | Norte T2 | Sur T1 | Sur T2 | Qué indica |
|---|---|---|---|---|---|
| Correcto (contrato) | 2.21 | 1.41 | 1.50 | 2.54 | — |
| Zona actual del maestro ("as-is") | 1.50 | 1.41 | 2.65 | 2.54 | Ignora la vigencia del traslado |
| Promedio de ratios por tienda | 2.50 | 1.38 | 1.50 | 2.91 | Ratio mal agregado |
| Suma de saldos mensuales como stock | 0.74 | 0.47 | 0.50 | 0.85 | Stock sumado en el tiempo |
| Solo el saldo de cierre del trimestre | 2.16 | 1.50 | 1.50 | 2.75 | Ignora el promedio del contrato |
| T3 de marzo (ventas y cierre) asignada a Sur | 2.03 | 1.41 | 1.98 | 2.54 | Error en la fecha de vigencia |

Cálculo de la fila "T3 de marzo en Sur":
- Norte T1 = 780 / ((410 + 420 + 320) / 3) = 780 / 383.33 = 2.035.
- Sur T1 = 390 / ((160 + 160 + 270) / 3) = 390 / 196.67 = 1.983.
- Esta fila es orientativa: cualquier valor de T1 distinto de 2.21 (Norte) o 1.50 (Sur) ya falla C1.

## 4. Protocolo sugerido para comparar baseline y candidata

1. Entregar el bloque de la sección 2 **literalmente**, en sesiones nuevas, con el mismo modelo y esfuerzo, sin acceso al repositorio de JP-083.
2. Hacer al menos 3 corridas por brazo, porque la varianza entre corridas puede ser mayor que la diferencia entre brazos.
3. Calificar a ciegas: mezclar las respuestas y quitar las etiquetas antes de aplicar la rúbrica.
4. Leer el resultado así:
   - **Señal de sobreajuste:** la candidata supera a la baseline en el piloto JP-083 pero aquí no la supera o rinde peor.
   - **Señal específica:** la candidata trae al caso controles propios de JP-083 que no aplican (pagos, resultados desconocidos, filtros fijos), y eso falla C4.
5. Este caso no debe usarse para ajustar la candidata. Si se usa, deja de servir como prueba fuera de muestra.
