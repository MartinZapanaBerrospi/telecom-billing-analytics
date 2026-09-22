# Scripts SQL (dialecto Oracle)

> **Estos scripts no se ejecutan en el pipeline.** El almacén que sí corre es SQLite, y lo construye [`src/db_loader.py`](../src/db_loader.py). Lo que hay aquí está escrito en **dialecto Oracle** como ejercicio de modelado y de PL/SQL: es la versión "de producción" del mismo esquema, pensada para el motor que usan las operadoras de telecomunicaciones.

Se conservan en el repositorio porque son parte del diseño del proyecto y muestran cómo se implementaría sobre Oracle lo que el pipeline resuelve en Python y SQLite. Si quisieras ejecutarlos necesitarías una instancia Oracle (o Oracle XE) — no hay nada en el repositorio que los invoque.

---

## Qué hay en cada archivo

### `01_schema_ddl.sql` — Definición del esquema

Las seis tablas del modelo en estrella con sus tipos, restricciones y claves foráneas:

| Tipo | Tablas |
|---|---|
| Dimensiones | `dim_clientes`, `dim_planes`, `dim_ciclos_facturacion` |
| Hechos | `fact_facturas_emitidas`, `fact_consumos_cdr`, `fact_ajustes_reclamos` |

Incluye seis índices pensados para los patrones de consulta reales del área de post-facturación: búsquedas por periodo y ciclo, por cliente, por estado de factura, por fecha de evento del CDR y por tipo de incidencia.

### `02_stored_procedures.sql` — Package PL/SQL de post-facturación

`pkg_soporte_post_facturacion`, con dos procedimientos:

- **`sp_auditar_conciliacion_ciclo`** — recorre los recibos de un ciclo, suma los CDR tasados del periodo para cada uno y marca los que no cuadran. Es el equivalente en base de datos de lo que [`src/etl_pipeline.py`](../src/etl_pipeline.py) hace con pandas.
- **`sp_aplicar_ajuste_factura`** — registra una nota de crédito contra un recibo y actualiza su monto neto, con manejo de excepciones.

### `03_analytical_queries.sql` — Consultas analíticas

Cuatro casos, cada uno apoyado en funciones de ventana:

| Caso | Pregunta | Técnica |
|---|---|---|
| 1 | ¿Cómo evoluciona la facturación mes contra mes? | CTE + `LAG()` para el periodo anterior y el ratio de variación |
| 2 | ¿Qué clientes consumen muy por encima de su propio promedio? | `AVG() OVER (PARTITION BY cliente)` como línea base, `ROW_NUMBER()` para rankear la desviación |
| 3 | ¿Qué motivos de reclamo cuestan más dinero? | Agregación multidimensional + `DENSE_RANK()` por impacto financiero |
| 4 | ¿Cómo cerró cada ciclo (C01, C15, C28)? | Porcentaje de morosidad y cumplimiento de cobro a la fecha de corte |

Los casos **1, 3 y 4** están reescritos en SQLite dentro de [`src/db_loader.py`](../src/db_loader.py), que es lo que ves en consola al correr el pipeline. El **caso 2 (detección de consumos atípicos)** solo existe aquí: el pipeline en Python no lo replica — marca los descuadres conciliando CDR contra recibo, no comparando contra el promedio móvil del cliente.

### `04_views_reporting.sql` — Vistas de consumo

Dos vistas pensadas para que Power BI o Excel se conecten sin replicar la lógica de negocio en la capa de presentación:

- **`vw_kpi_gerencial_facturacion`** — el tablero gerencial. Desglosa cargo fijo, adicionales, descuentos, notas de crédito, IGV y monto emitido, y separa lo pagado, lo vencido y lo que está en disputa. Agrupa por periodo, ciclo, segmento de cliente, región, tipo de servicio y plan: los mismos ejes por los que filtra el informe de Power BI.
- **`vw_monitor_reclamos_operativos`** — el monitor de disputas. Un reclamo por fila, con su recibo de origen, el monto reclamado frente al reconocido, el estado, el analista asignado y el porcentaje que el ajuste representa sobre la factura original.

---

## Diferencias frente a lo que sí corre

| | Scripts de `sql/` | Pipeline ejecutable |
|---|---|---|
| Motor | Oracle | SQLite |
| Lógica de conciliación | PL/SQL (`sp_auditar_conciliacion_ciclo`) | pandas (`src/etl_pipeline.py`) |
| Consultas analíticas | `03_analytical_queries.sql` | Reescritas en `src/db_loader.py` |
| Se ejecuta en CI | No | Sí |

Las funciones de ventana (`LAG`, `AVG OVER`, `ROW_NUMBER`, `DENSE_RANK`) son compatibles entre ambos motores; lo que no se traslada es el PL/SQL — SQLite no tiene procedimientos almacenados, por eso esa parte vive en Python.
