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
│   │       └── _Medidas.tmdl               # Las 18 medidas DAX, en tabla sin datos
│   └── diagramLayout.json                  # Posición de las tablas en la vista de modelo
│
└── telecom_analytics.Report/               # El informe: páginas y visuales
    ├── definition/
    │   ├── report.json                     # Tema base y ajustes del informe
    │   ├── pages/pages.json                # Orden de las páginas y cuál abre por defecto
    │   └── pages/<página>/
    │       ├── page.json                   # Lienzo: 1920×1080, fondo y título
    │       └── visuals/<visual>/visual.json
    └── StaticResources/                    # Tema base Fluent2 que trae Power BI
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

Las 18 medidas viven en `_Medidas.tmdl`, una tabla sin datos que existe solo para agruparlas. Están repartidas en tres carpetas de visualización:

| Carpeta | Nº | Medidas |
|---|---|---|
| `1. Core Facturación` | 5 | Facturación Total, Total Cargo Fijo, Total Consumo Extra, Total Notas Crédito, Facturación Neta |
| `2. Time Intelligence (MoM)` | 3 | Facturación Mes Anterior, Delta Facturación MoM, Variación MoM % |
| `3. Revenue Assurance & KPIs` | 10 | Tasa Error Tasación %, Monto Recaudado, Efectividad Cobranza %, Cartera en Mora, Promedio Días Mora, Total Suscriptores, Total CDRs Tasados, Total Costo Tasado CDR, Total Monto Ajustado NC, Total Reclamos Registrados |

Al estar en TMDL, una medida se revisa como se revisa código: `git diff` sobre `_Medidas.tmdl` muestra exactamente qué expresión DAX cambió.

---

## Las tres páginas del informe

Lienzo de 1920×1080 en las tres, con una cabecera de texto (`banner_header`) que da título y contexto.

### 1. Resumen ejecutivo (`page_01_resumen`)
> ¿Cuánto se emitió y cuánto quedó neto? ¿Cómo evoluciona mes a mes y cómo se reparte?

| Visual | Tipo | Qué muestra |
|---|---|---|
| `card_fact_total` · `card_fact_neta` · `card_var_mom` · `card_suscriptores` · `card_efectividad` | Tarjetas KPI | Facturación Total, Facturación Neta, Variación MoM %, Total Suscriptores y Efectividad Cobranza % |
| `chart_evolucion` | Línea | Facturación Neta por `dim_calendario[Periodo]` |
| `chart_ciclos` | Anillo | Facturación Neta por `dim_ciclos_facturacion[codigo_ciclo]` |
| `chart_segmentos` | Barras agrupadas | Total Cargo Fijo por `dim_planes[segmento]` |
| `tabla_planes` | Tabla | Plan, segmento y tipo de servicio, con suscriptores, cargo fijo, consumo extra y facturación total y neta |

### 2. Auditoría de tasación (`page_02_auditoria`)
> ¿Cuántos recibos están descuadrados frente a sus CDR y qué incidencias predominan?

| Visual | Tipo | Qué muestra |
|---|---|---|
| `card_tasa_error` · `card_total_nc` · `card_total_cdrs` · `card_total_extra` | Tarjetas de control | Tasa Error Tasación %, Total Notas Crédito, Total CDRs Tasados y Total Consumo Extra |
| `chart_trafico_cdrs` | Columnas agrupadas | Total Costo Tasado CDR por `fact_consumos_cdr[tipo_trafico]` (voz, datos, roaming) |
| `chart_incidencias` | Anillo | Total Monto Ajustado NC por `fact_ajustes_reclamos[tipo_incidencia]` |
| `tabla_ajustes` | Tabla | Reclamo a reclamo: número, periodo, tipo de incidencia, monto reclamado frente a monto reconocido, estado y analista |

### 3. Cobranza y mora (`page_03_cobranzas`)
> ¿Qué porcentaje se recaudó, cuánto hay en mora y en qué regiones?

| Visual | Tipo | Qué muestra |
|---|---|---|
| `card_monto_recaudado` · `card_cartera_mora` · `card_dias_mora` | Tarjetas financieras | Monto Recaudado, Cartera en Mora y Promedio Días Mora |
| `chart_estado_facturas` | Anillo | Facturación Total por `fact_facturas_emitidas[estado_factura]` (pagada, pendiente, vencida) |
| `chart_mora_region` | Barras agrupadas | Cartera en Mora por `dim_clientes[region]` |
| `tabla_mora_cliente` | Tabla | Corte por región, segmento y estado de línea, con recaudado, cartera en mora y efectividad de cobranza |

---

## Sobre el tema visual

El informe usa el tema base **Fluent2** que trae Power BI Desktop, declarado en `report.json` y guardado en `StaticResources/SharedResources/BaseThemes/`. Casi ningún visual fija colores a mano: los tres únicos que lo hacen (`#FFFFFF`, `#93C5FD`, `#38BDF8`) son acentos puntuales de las cabeceras. Todo lo demás hereda del tema base.

Si quisieras cambiar la identidad visual del tablero completo, el camino es aplicar un tema personalizado desde *Ver → Temas → Buscar temas*: reemplaza la paleta sin tocar ningún visual.

---

## Cómo se construyó el informe

Los JSON de `telecom_analytics.Report/definition/pages/` se generaron programáticamente con [`tools/pbir_builder.py`](../tools/pbir_builder.py) en lugar de arrastrar visuales uno por uno. Ese script **ya no está sincronizado** con lo que hay versionado: Power BI Desktop reescribió los archivos al guardar y algunos visuales se ajustaron después, así que ejecutarlo borraría esos cambios. Está documentado como andamiaje histórico, no como parte del pipeline. Para modificar el tablero, edítalo en Desktop o toca el `visual.json` correspondiente.
