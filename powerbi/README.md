# Proyecto de Power BI (PBIP + TMDL)

El tablero se guarda como **Power BI Project** (`.pbip`) en lugar de `.pbix`. La diferencia importa: un `.pbix` es un binario opaco que Git no sabe comparar, mientras que un `.pbip` deja el modelo semántico y el informe como archivos de texto (TMDL y JSON) que se versionan, se revisan en un *diff* y se pueden editar fuera de Power BI Desktop.

Este README documenta cómo está organizada esa carpeta y por qué cada pieza está donde está. El contexto del proyecto, el dataset y los resultados del análisis están en el [README principal](../README.md).

---

## Cómo abrirlo

1. Genera los datos primero — el modelo lee los CSV de `data/`, que no se versionan:
   ```bash
   python src/generator.py
   ```
2. Abre `telecom_analytics.pbip` con **Power BI Desktop** (versión de diciembre 2023 o posterior, con la vista previa de *Power BI Project* habilitada).
3. Si clonaste el repositorio en otra ruta, las consultas fallarán: **las rutas a los CSV son absolutas**, tal como las escribe Power BI Desktop. Ve a *Inicio → Transformar datos → Configuración del origen de datos* y apunta la carpeta a tu copia de `data/`.

---

## Qué hay en cada carpeta

```
powerbi/
├── telecom_analytics.pbip                  # Punto de entrada: lo que abres en Desktop
│
├── telecom_analytics.SemanticModel/        # El modelo: tablas, relaciones y DAX
│   ├── definition/
│   │   ├── model.tmdl                      # Cultura, orden de carga y opciones globales
│   │   ├── relationships.tmdl              # Las 11 relaciones, con nombre propio
│   │   ├── database.tmdl
│   │   ├── cultures/es-PE.tmdl             # Traducciones y formato regional
│   │   └── tables/                         # Una tabla por archivo
│   │       ├── dim_calendario.tmdl         # Calendario propio (marcado como tabla de fechas)
│   │       ├── dim_clientes.tmdl
│   │       ├── dim_planes.tmdl
│   │       ├── dim_ciclos_facturacion.tmdl
│   │       ├── fact_facturas_emitidas.tmdl
│   │       ├── fact_consumos_cdr.tmdl
│   │       ├── fact_ajustes_reclamos.tmdl
│   │       └── _Medidas.tmdl               # Las 66 medidas DAX, en tabla sin datos
│   └── diagramLayout.json                  # Posición de las tablas en la vista de modelo
│
└── telecom_analytics.Report/               # El informe: páginas y visuales
    ├── definition/
    │   ├── report.json                     # Temas (base y propio) y ajustes del informe
    │   ├── pages/pages.json                # Orden de las páginas y cuál abre por defecto
    │   └── pages/<página>/
    │       ├── page.json                   # Lienzo de 1280×720; en las de detalle, el drill-through
    │       └── visuals/<visual>/visual.json
    └── StaticResources/                    # Tema base Fluent2 y tema propio Telecom_Billing.json
```

Los archivos `.pbi/localSettings.json` y `.pbi/cache.abf` que verás en tu disco **no se versionan** (están en el `.gitignore`): el primero guarda firmas cifradas atadas a tu cuenta de Windows y el segundo es el caché binario del modelo, que Power BI reescribe por completo cada vez que guardas. Si los versionaras, cada commit arrastraría megabytes de ruido binario.

---

## El modelo semántico

Esquema en estrella: tres tablas de hechos sobre dimensiones compartidas.

```mermaid
erDiagram
    dim_clientes            ||--o{ fact_facturas_emitidas : id_cliente
    dim_planes              ||--o{ fact_facturas_emitidas : id_plan
    dim_ciclos_facturacion  ||--o{ fact_facturas_emitidas : id_ciclo
    dim_calendario          ||--o{ fact_facturas_emitidas : fecha_emision
    dim_clientes            ||--o{ fact_consumos_cdr      : id_cliente
    dim_planes              ||--o{ fact_consumos_cdr      : id_plan
    dim_calendario          ||--o{ fact_consumos_cdr      : fecha_evento
    dim_clientes            ||--o{ fact_ajustes_reclamos  : id_cliente
    dim_calendario          ||--o{ fact_ajustes_reclamos  : fecha_reclamo
    fact_facturas_emitidas  ||--o{ fact_ajustes_reclamos  : id_factura
```

Nueve de las once relaciones están activas. Dos quedan **inactivas a propósito**, porque activarlas crearía caminos de filtro ambiguos:

| Relación inactiva | Por qué |
|---|---|
| `rel_ajustes_facturas` | Un reclamo ya llega a las facturas por `dim_clientes` y por `dim_calendario`. Activarla además por `id_factura` crea un ciclo de filtrado; se deja declarada para poder invocarla puntualmente con `USERELATIONSHIP`. |
| `rel_clientes_ciclos` | El ciclo de corte ya filtra desde la tabla de hechos. Colgarlo también del cliente duplicaría la ruta hacia `fact_facturas_emitidas`. |

Las decisiones de modelado (calendario propio, importes como `Currency.Type`, cultura `en-US` en Power Query, claves de fecha sin hora) están explicadas con su motivo en el [README principal](../README.md#modelo-dimensional). Resumen de los problemas que resolvieron: nueve tablas de fecha ocultas, importes redondeados a entero, `129.8` leído como `1298` y relaciones de fecha que no casaban ninguna fila.

---

## Las medidas DAX

Las medidas viven en `_Medidas.tmdl`, una tabla sin datos que existe solo para agruparlas. Las 18 originales siguen en sus tres carpetas; el rediseño del tablero agregó una cuarta:

| Carpeta | Nº | Medidas |
|---|---|---|
| `1. Core Facturación` | 5 | Facturación Total, Total Cargo Fijo, Total Consumo Extra, Total Notas Crédito, Facturación Neta |
| `2. Time Intelligence (MoM)` | 4 | Facturación Último Mes, Facturación Mes Anterior, Delta Facturación MoM, Variación MoM % |
| `3. Revenue Assurance & KPIs` | 10 | Tasa Error Tasación %, Monto Recaudado, Efectividad Cobranza %, Cartera en Mora, Promedio Días Mora, Total Suscriptores, Total CDRs Tasados, Total Costo Tasado CDR, Total Monto Ajustado NC, Total Reclamos Registrados |
| `4. Tablero gerencial` | 47 | Indicadores derivados (mora sobre lo facturado, sobrefacturación de datos, recibos descuadrados, mora con más de 30 días…), valores de tarjeta en millones o miles, y medidas ocultas que arman el texto y el color de cada comparación |

**Corrección de la variación mensual.** La tarjeta «Variación MoM» del tablero anterior marcaba siempre 0,00 %. La medida desplazaba el calendario completo un mes con `DATEADD`, y como el calendario cubre 2025–2026 y los datos solo setiembre 2025 – febrero 2026, el «mes anterior» terminaba sumando los mismos seis meses. Ahora la medida toma el último mes con recibos en el contexto y lo compara con el mes previo: sin filtros da febrero 2026 contra enero 2026 (+0,04 %), y dentro de un gráfico por mes da cada mes contra el anterior.

Al estar en TMDL, una medida se revisa como se revisa código: `git diff` sobre `_Medidas.tmdl` muestra exactamente qué expresión DAX cambió.

### Columnas legibles

El tablero no muestra ningún código en mayúsculas ni nombre de campo. Para eso el modelo tiene columnas calculadas con la etiqueta en español y una columna oculta que fija su orden:

| Tabla | Columna | Ejemplo |
|---|---|---|
| `fact_facturas_emitidas` | Estado de cobro (orden: Orden estado) | `PAGADA` → Cobrado |
| `fact_facturas_emitidas` | Tramo de atraso (orden: Orden tramo) | 45 días vencido → 31 a 60 días |
| `fact_ajustes_reclamos` | Incidencia, Estado del reclamo, Mes del reclamo | `SOBREFACTURACION_DATOS` → Sobrefacturación de datos |
| `fact_consumos_cdr` | Tipo de tráfico | `ROAMING_INTERNACIONAL` → Roaming internacional |
| `dim_ciclos_facturacion` | Ciclo | Ciclo 15: Corporativo, Pyme y Fibra Empresas |
| `dim_calendario` | Mes (orden: Anio_Mes) | 2025-09-01 → set-25 |

---

## Las páginas del informe

Lienzo de 1280 × 720 con márgenes de 24 px, la misma grilla y el mismo tema que los otros tableros del portafolio. Cada página sigue el mismo esquema: título que es la conclusión, cuatro tarjetas con su comparación, un gráfico principal con la barra clave en color, un apoyo a la derecha, una línea de acción y el pie que avisa que los datos son sintéticos.

### 1. Resumen (`page_01_resumen`)
> **Se cobró el 77 % de lo facturado**

| Visual | Tipo | Qué muestra |
|---|---|---|
| `kpi_efectividad` · `kpi_facturado` · `kpi_vencido` · `kpi_notas_credito` | Tarjeta + línea de comparación | Efectividad 76,6 % (S/ 1,62 millones sin cobrar), facturado S/ 6,91 millones (+0,04 % el último mes), vencido S/ 1,36 millones (19,6 % de lo facturado) y notas de crédito S/ 115 mil (1,67 %) |
| `composicion_mensual` | Columnas apiladas al 100 % | Qué parte de lo facturado cada mes está cobrada (azul), vencida (rojo) o por vencer / en reclamo (gris) |
| `tabla_segmentos` | Tabla de 3 filas | Facturado, cobrado y vencido por segmento (el vencido en rojo si supera el promedio); clic derecho → *Obtener detalles* abre el detalle del segmento |

### 2. Conciliación y tasación (`page_02_auditoria`)
> **La sobrefacturación de datos explica el 43 % de las notas de crédito**

| Visual | Tipo | Qué muestra |
|---|---|---|
| `kpi_notas_credito` · `kpi_sobrefacturacion` · `kpi_reclamos` · `kpi_descuadrados` | Tarjeta + comparación | S/ 115 mil en notas de crédito, S/ 50 mil por sobrefacturación de datos, 668 reclamos (76,5 % procede) y 798 recibos descuadrados frente a sus CDR (1,53 %) |
| `nc_por_incidencia` | Barras horizontales | Notas de crédito por tipo de incidencia; sobrefacturación de datos en rojo, el resto en gris. Abre el detalle de la incidencia |
| `nc_mensual` | Columnas desde cero | Notas de crédito sobre lo facturado, mes a mes: el error se repite todos los meses |
| `tabla_reclamos` | Tabla de 4 filas | Reclamos y monto reconocido por resultado (procede, en parte, no procede, en evaluación) |

Este visual reemplaza las cuatro columnas de «Total Costo Tasado CDR» por tipo de tráfico, que eran iguales (unos S/ 59 mil cada una) y no decían nada.

### 3. Cobranza (`page_03_cobranzas`)
> **S/ 1,36 millones en mora, con 56 días promedio de atraso**

| Visual | Tipo | Qué muestra |
|---|---|---|
| `kpi_recaudado` · `kpi_mora` · `kpi_dias` · `kpi_mora_30` | Tarjeta + comparación | Cobrado S/ 5,30 millones, cartera en mora S/ 1,36 millones, 55,7 días promedio de atraso y S/ 1,10 millones con más de 30 días (81 % de la mora) |
| `mora_por_tramo` | Columnas | Cartera en mora por días de atraso; los tramos de 31 a 90 días (75 % de la mora) en rojo |
| `mora_por_region` | Barras horizontales, todas grises | Mora sobre lo facturado por región: todas entre 18,5 % y 20,9 %, sin un foco. Abre el detalle de la región |

### Páginas de detalle (ocultas, por *drill-through*)

No aparecen en la navegación del informe publicado: se abren con clic derecho → *Obtener detalles* desde el visual indicado, y tienen un botón *Volver*.

| Página | Se abre desde | Qué muestra |
|---|---|---|
| `d1_segmento` | Tabla de segmentos (página 1) | Facturación, cobro y notas de crédito por plan y por ciclo de facturación |
| `d2_incidencia` | Barras de incidencias (página 2) | Cada reclamo de esa incidencia: número, mes, estado, monto reclamado y reconocido |
| `d3_region` | Barras de regiones (página 3) | Clientes con recibos vencidos de esa región, de mayor a menor deuda |

---

## Sobre el tema visual

El informe usa el tema propio `Telecom_Billing.json` (en `StaticResources/RegisteredResources/`), con la misma paleta, tipografía y fondos que `SBS_Risk.json` del proyecto de referencia del portafolio: azul `#2a78d6` para lo que se cobra o se destaca en positivo, rojo `#e34948` para lo que es problema, grises para el contexto, fondo `#fcfcfb` y tarjetas `#f3f2ef`. El tema base Fluent2 de Power BI queda debajo como respaldo.

---

## Cómo se construyó el informe

Los JSON de `telecom_analytics.Report/` se generan con [`tools/build_report.py`](../tools/build_report.py): ahí están el tema, la posición de cada visual, sus campos y su formato. Para cambiar el tablero se edita ese script y se regenera:

```bash
python tools/build_report.py
```

Power BI Desktop reescribe los archivos al guardar (fin de línea, orden de claves). Antes de cada commit conviene volver a correr el script para que el diff muestre solo cambios reales. Las capturas de `docs/img/` se toman con [`tools/capturas.ps1`](../tools/capturas.ps1), que cambia de página con UI Automation y captura la ventana sin mover el mouse.
