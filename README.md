# Telecom Billing Analytics

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![SQLite](https://img.shields.io/badge/SQLite-DWH%20local-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Power BI](https://img.shields.io/badge/Power%20BI-PBIP%20%2B%20TMDL-F2C811?logo=powerbi&logoColor=black)](https://learn.microsoft.com/power-bi/developer/projects/projects-overview)
[![Tests](https://img.shields.io/badge/pytest-5%20pruebas-0A9EDC?logo=pytest&logoColor=white)](tests/test_pipeline.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Caso de estudio de **analítica de facturación y cobranza en telecomunicaciones**: un pipeline que genera un dataset sintético de ciclos de facturación, lo carga en un almacén dimensional, concilia los consumos contra lo facturado y publica los resultados en un tablero de Power BI y un reporte operativo en Excel.

> **Alcance del proyecto.** Es un proyecto personal de aprendizaje. **Los datos son sintéticos**, generados por [`src/generator.py`](src/generator.py) con semilla fija (`random.seed(42)`): no provienen de ninguna empresa ni contienen información real de clientes. Todas las cifras de este README se calculan sobre ese dataset y se pueden reproducir con los comandos de la sección [Cómo reproducirlo](#cómo-reproducirlo).

---

## El problema que modela

En la facturación masiva de telecomunicaciones, cada suscriptor recibe un recibo mensual compuesto por un cargo fijo de plan más los consumos adicionales tasados a partir de los **CDR** (*Call Detail Records*: eventos de voz, datos y roaming). El parque se divide en **ciclos de corte** (C01, C15, C28) para repartir la carga de tasación y emisión.

Dos cosas pueden salir mal, y ambas cuestan dinero:

1. **Descuadres de tasación.** Lo facturado como consumo adicional no coincide con la suma de los CDR del periodo. El cliente reclama, se emite una nota de crédito y el ingreso se pierde.
2. **Deterioro de la cobranza.** Los recibos emitidos no se pagan y la cartera envejece.

El área de post-facturación necesita responder cada mes: cuánto se emitió, cuánto se reconoció en notas de crédito, qué recibos están descuadrados frente a sus CDR, qué tipos de reclamo predominan y cómo evoluciona la mora por ciclo y región.

---

## Qué construí

| Capa | Tecnología | Qué hace |
|---|---|---|
| Generación de datos | Python (pandas, numpy) | Crea el parque de suscriptores, planes, ciclos, recibos, CDR y reclamos con reglas de negocio y descuadres inyectados de forma controlada |
| Almacén analítico | SQLite | Esquema dimensional en estrella con claves foráneas, cargado desde los CSV |
| Consultas analíticas | SQL (funciones de ventana y CTE) | Variación mensual (MoM) con `LAG()`, ranking de fugas de ingreso por tipo de reclamo con `DENSE_RANK()` y control de cierre por ciclo de corte |
| Conciliación y reporte | Python (pandas, openpyxl) | Cruza CDR contra recibos, calcula tasa de error y morosidad, y genera un libro Excel multihoja con formato |
| Modelo semántico | Power BI (PBIP + TMDL) | Modelo en estrella con calendario propio y 66 medidas DAX versionadas como texto |
| Tablero | Power BI (PBIR generado por script) | Tres páginas para gerencia con título-conclusión y tres páginas de detalle por *drill-through* |
| Pruebas | pytest | Valida la existencia de los datasets y la integridad contable de cada recibo |
| Integración continua | GitHub Actions | Ejecuta el pipeline y las pruebas en cada push |

También incluyo scripts SQL en **dialecto Oracle** (`sql/`) con el DDL del esquema, un *package* PL/SQL de auditoría de ciclos y vistas de reporting. Son material de modelado y práctica del dialecto: **el pipeline ejecutable corre sobre SQLite**, no sobre Oracle (ver [Limitaciones](#limitaciones-conocidas)).

---

## El dataset generado

| Entidad | Volumen | Detalle |
|---|---|---|
| Recibos emitidos | 52 066 | 6 periodos, de 2025-09 a 2026-02 |
| Suscriptores facturados | 9 558 | de un parque de 10 000 clientes |
| Eventos CDR tasados | 23 803 | voz, datos y roaming |
| Reclamos de post-facturación | 668 | 5 tipos de incidencia |
| Facturación emitida | S/ 6 913 605.90 | IGV de 18% incluido |

---

## Arquitectura

```mermaid
flowchart LR
    G["generator.py<br/>datos sintéticos"] --> CSV[("CSV en /data")]
    CSV --> DB["db_loader.py<br/>DWH en SQLite"]
    CSV --> ETL["etl_pipeline.py<br/>conciliación"]
    DB --> Q["Consultas analíticas<br/>funciones de ventana"]
    ETL --> XLS["Reporte operativo<br/>Excel multihoja"]
    CSV --> PBI["Power BI<br/>modelo en estrella + DAX"]
```

---

## Modelo dimensional

```mermaid
erDiagram
    dim_clientes ||--o{ fact_facturas_emitidas : id_cliente
    dim_planes ||--o{ fact_facturas_emitidas : id_plan
    dim_ciclos_facturacion ||--o{ fact_facturas_emitidas : id_ciclo
    dim_calendario ||--o{ fact_facturas_emitidas : fecha_emision
    dim_clientes ||--o{ fact_consumos_cdr : id_cliente
    dim_planes ||--o{ fact_consumos_cdr : id_plan
    dim_calendario ||--o{ fact_consumos_cdr : fecha_evento
    dim_clientes ||--o{ fact_ajustes_reclamos : id_cliente
    dim_calendario ||--o{ fact_ajustes_reclamos : fecha_reclamo
    fact_facturas_emitidas ||--o{ fact_ajustes_reclamos : id_factura
```

Son 11 relaciones en total; 9 quedan activas y 2 se declaran inactivas a propósito para no crear caminos de filtro ambiguos. El detalle está en [`powerbi/README.md`](powerbi/README.md#el-modelo-semántico).

**Decisiones de modelado y por qué:**

- **Esquema en estrella.** Tres tablas de hechos (recibos, CDR y reclamos) sobre dimensiones compartidas. Los reclamos cuelgan del recibo porque un reclamo siempre nace de un comprobante concreto.
- **Calendario propio y auto fecha/hora desactivado.** Power BI crea por defecto una tabla de fechas oculta por cada columna de fecha: aquí eran **nueve tablas ocultas** que inflaban el modelo y competían con el calendario real. Al desactivar la opción, la inteligencia de tiempo queda en una sola tabla marcada como tabla de fechas, que es la que usan las medidas de variación mensual.
- **Importes como decimal, no como entero.** Power Query había tipado los montos con `Int64.Type`, lo que redondeaba cada importe y desviaba los totales del tablero respecto de los datos de origen. Ahora usan `Currency.Type` con formato `S/ #,##0.00`.
- **Configuración regional explícita en Power Query.** Las consultas no declaraban cultura, así que con la configuración regional en español un importe como `129.8` se leía como `1298`: la facturación total del tablero marcaba S/ 469 millones en lugar de S/ 6.9 millones. Ahora cada `Table.TransformColumnTypes` fija `"en-US"`, que es el formato en el que el generador escribe los CSV. Los archivos también se leen como UTF-8 (antes, cuatro tablas usaban Windows-1252 y rompían las tildes).
- **Claves de fecha sin hora.** Los CDR y los reclamos traen fecha con hora, y el calendario tiene fechas a medianoche: la relación no casaba ninguna fila y las medidas de esas tablas no respondían al filtro de periodo. Se añadieron columnas derivadas `fecha_evento` y `fecha_reclamo` (solo fecha) como claves hacia `dim_calendario`, conservando la marca de tiempo original para análisis por hora.
- **Relaciones explícitas y nombradas.** Se desactivó la detección automática de relaciones; cada relación se declara con nombre propio (`rel_facturas_clientes`, `rel_calendario_facturas`, …) en [`relationships.tmdl`](powerbi/telecom_analytics.SemanticModel/definition/relationships.tmdl).

---

## Medidas DAX

Las 66 medidas están en [`_Medidas.tmdl`](powerbi/telecom_analytics.SemanticModel/definition/tables/_Medidas.tmdl), en cuatro carpetas:

| Carpeta | Medidas | Para qué |
|---|---|---|
| Core facturación | Facturación Total, Total Cargo Fijo, Total Consumo Extra, Total Notas Crédito, Facturación Neta | Composición del ingreso emitido y su neto tras notas de crédito |
| Inteligencia de tiempo | Facturación Último Mes, Facturación Mes Anterior, Delta Facturación MoM, Variación MoM % | Último mes con datos contra el mes previo |
| Aseguramiento y cobranza | Tasa Error Tasación %, Monto Recaudado, Efectividad Cobranza %, Cartera en Mora, Promedio Días Mora, Total Suscriptores, Total CDRs Tasados, Total Costo Tasado CDR, Total Monto Ajustado NC, Total Reclamos Registrados | Calidad de la facturación y salud de la cartera |
| Tablero gerencial | 47 medidas | Indicadores derivados (mora sobre lo facturado, mora con más de 30 días, recibos descuadrados…), valores de tarjeta y medidas ocultas con el texto y el color de cada comparación |

La variación mensual se corrigió en el rediseño: la versión anterior desplazaba todo el calendario un mes con `DATEADD` y, como el calendario cubre 2025–2026 pero los datos solo seis meses, comparaba el periodo consigo mismo y daba siempre 0,00 %. Ahora compara el último mes con recibos del contexto contra el anterior:

```dax
Facturación Mes Anterior =
VAR _ultima = MAX(fact_facturas_emitidas[fecha_emision])
VAR _inicio = EOMONTH(_ultima, -2) + 1
VAR _fin = EOMONTH(_ultima, -1)
RETURN
    IF(NOT ISBLANK(_ultima),
       CALCULATE([Facturación Total], REMOVEFILTERS(dim_calendario),
                 DATESBETWEEN(dim_calendario[Date], _inicio, _fin)))

Variación MoM % = DIVIDE([Delta Facturación MoM], [Facturación Mes Anterior])   -- feb-26 vs ene-26: +0,04 %
```

---

## El tablero

**[Ver el tablero publicado](https://app.powerbi.com/view?r=eyJrIjoiNWExZmMwMjAtYTY3My00NjFlLTg1Y2UtYjg0ZGM3ZDhkODFkIiwidCI6IjFlYmE0NDNmLTIzZTUtNDUzNC05MGQxLTA5NzZhYWJlODZhYyIsImMiOjR9&pageName=page_01_resumen)** · definido como código en [`tools/build_report.py`](tools/build_report.py)

Sigue el mismo estándar gerencial que los demás tableros del portafolio: el título de cada página es la conclusión, cuatro tarjetas con su comparación, la barra clave en color y el resto en gris, una sola línea de *Acción* y el detalle en páginas de *drill-through*. El pie de cada página avisa que los datos son sintéticos.

| Página | Título (la conclusión) | Gráfico principal |
|---|---|---|
| **1. Resumen** | Se cobró el 77 % de lo facturado | Qué parte de lo facturado cada mes está cobrada, vencida o por vencer |
| **2. Conciliación y tasación** | La sobrefacturación de datos explica el 43 % de las notas de crédito | Notas de crédito por tipo de incidencia, con la sobrefacturación de datos en rojo |
| **3. Cobranza** | S/ 1,36 millones en mora, con 56 días promedio de atraso | Mora por días de atraso: 75 % tiene entre 31 y 90 días |

![Resumen](docs/img/01_resumen.png)
![Conciliación y tasación](docs/img/02_conciliacion.png)
![Cobranza](docs/img/03_cobranza.png)

Las páginas de detalle (por segmento, por incidencia y por región) están ocultas y se abren con clic derecho → *Obtener detalles*. La descripción de cada visual está en [`powerbi/README.md`](powerbi/README.md#las-páginas-del-informe).

---

## Qué muestra el análisis

Resultados sobre el dataset sintético generado con la semilla por defecto:

| Indicador | Valor | Lectura |
|---|---|---|
| Facturación emitida | S/ 6 913 605.90 | 52 066 recibos en 6 periodos |
| Notas de crédito reconocidas | S/ 115 315.71 | **1.67%** de lo emitido se devuelve por errores de tasación |
| Facturación neta | S/ 6 798 290.19 | Ingreso real después de ajustes |
| Recibos descuadrados frente a CDR | 798 (1.53%) | Casos donde lo facturado no coincide con el consumo tasado |
| Procedencia de reclamos | 76.5% | Procede total o parcialmente; se reconoce el 68.8% del monto reclamado |
| Efectividad de cobranza | 76.6% | Sobre el monto emitido |
| Cartera en mora | S/ 1 357 196.18 | Con 55.7 días promedio de atraso |
| Incidencia más frecuente | Sobrefacturación de datos | 42% de los reclamos y 43% del monto en notas de crédito |
| Mora con más de 30 días | S/ 1 099 627.77 | 81% de la cartera en mora; ninguna región se aparta (18.5% a 20.9% de lo facturado) |

---

## Cómo reproducirlo

Requisitos: Python 3.10 o superior. Power BI Desktop solo si quieres abrir el tablero.

```bash
git clone https://github.com/MartinZapanaBerrospi/telecom-billing-analytics.git
cd telecom-billing-analytics
pip install -r requirements.txt
```

```bash
python src/generator.py      # 1. genera los CSV sintéticos en data/
python src/db_loader.py      # 2. carga el DWH en SQLite y corre las consultas analíticas
python src/etl_pipeline.py   # 3. concilia y genera el reporte Excel
pytest tests/ -q             # 4. valida la integridad contable del dataset
```

Los datos no se versionan (`data/` está en `.gitignore`): se regeneran con el primer comando y, por la semilla fija, cualquiera obtiene exactamente las mismas cifras de este README.

**Para abrir el tablero:** abre `powerbi/telecom_analytics.pbip` en Power BI Desktop. Las consultas apuntan a la ruta local de los CSV, así que ajusta la carpeta en *Transformar datos* si clonaste el repositorio en otra ubicación.

---

## Estructura del repositorio

```
telecom-billing-analytics/
│
├── src/                       # El pipeline ejecutable, en orden de ejecución
│   ├── generator.py           # 1. Genera el dataset sintético en data/
│   ├── db_loader.py           # 2. Carga el DWH en SQLite y corre las consultas
│   └── etl_pipeline.py        # 3. Concilia CDR vs. recibos y emite el Excel
│
├── sql/                       # Esquema, PL/SQL y vistas en dialecto Oracle
│   └── README.md              #    → qué es cada script y por qué no se ejecuta
│
├── powerbi/                   # Proyecto .pbip: modelo semántico (TMDL) e informe
│   └── README.md              #    → estructura del modelo, medidas y visuales
│
├── docs/
│   ├── BUSINESS_LOGIC.md      # Reglas del dominio: ciclos, IGV, notas de crédito
│   └── img/                   # Capturas del tablero
│
├── tests/
│   └── test_pipeline.py       # Integridad contable y referencial del dataset
│
├── tools/
│   ├── build_report.py        # Genera el informe de Power BI (páginas, visuales y tema)
│   └── capturas.ps1           # Captura las páginas abiertas en Power BI Desktop
│
├── .github/workflows/ci.yml   # Corre el pipeline y las pruebas en cada push
├── requirements.txt
└── data/                      # Salida del pipeline. Generado, no versionado.
```

Cada carpeta con lógica propia tiene su README: [`sql/README.md`](sql/README.md) explica los scripts de Oracle y en qué se diferencian de lo que sí corre, y [`powerbi/README.md`](powerbi/README.md) documenta el modelo semántico, las medidas y los visuales de cada página.

**Sobre `tools/build_report.py`:** el informe de Power BI se escribe desde ese script, no a mano en Desktop. Así el diseño de cada página se revisa en un *diff* y se regenera igual. Power BI Desktop reescribe los archivos al guardar, así que antes de cada commit se vuelve a correr `python tools/build_report.py`.

---

## Limitaciones conocidas

Lo que este proyecto **no** es, para no confundir a quien lo evalúe:

- **Los datos son sintéticos.** Las cifras reflejan las reglas del generador, no el comportamiento real de una operadora: no hay conclusiones extrapolables a una empresa concreta.
- **El motor es SQLite, no Oracle.** Los scripts de `sql/` están escritos en dialecto Oracle (PL/SQL) como ejercicio de modelado y no se ejecutan en el pipeline; el almacén que sí corre es SQLite.
- **Las rutas del modelo de Power BI son absolutas**, tal como las guarda Power BI Desktop: hay que ajustarlas al clonar.

---

## Autor

**Martín Zapana Berrospi** — Estudiante de Ingeniería de Sistemas (9no ciclo) y Bachiller en Ciencias con mención en Matemática, Universidad Nacional de Ingeniería (UNI).

[Portafolio](https://www.martinzapana.com) · [LinkedIn](https://www.linkedin.com/in/martin-eduardo-zapana-berrospi/) · [GitHub](https://github.com/MartinZapanaBerrospi)
