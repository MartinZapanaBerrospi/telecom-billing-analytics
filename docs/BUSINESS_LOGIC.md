# Reglas de negocio: facturación y aseguramiento de ingresos

Este documento describe el dominio que modela el proyecto: cómo funciona la facturación masiva de un operador de telecomunicaciones en el mercado peruano y qué tiene que vigilar el área de post-facturación. Es la referencia que explica **por qué** el generador produce los datos que produce y por qué el tablero mide lo que mide.

Cada regla indica si el código la implementa o si es solo contexto de dominio. Las que se implementan llevan el archivo y la línea donde viven, para que se puedan contrastar.

---

## 1. Ciclos de facturación

Para repartir la carga de los motores de tasación y de la emisión de comprobantes, el parque de suscriptores se parte en tres ciclos de corte. Cada uno factura los consumos del periodo que cierra en su día de corte.

| Ciclo | Día de corte | Emisión del recibo | Vencimiento | Segmento típico |
|---|---|---|---|---|
| **C01** | 1 | Día 5 | Día 25 | Residencial y personas |
| **C15** | 15 | Día 20 | Día 10 del mes siguiente | Corporativo, pyme y fibra empresas (B2B) |
| **C28** | 28 | Día 2 del mes siguiente | Día 22 del mes siguiente | Masivo pospago y provincias |

*Implementado* — el calendario de cada ciclo está codificado en [`src/generator.py`](../src/generator.py) (definición de `dim_ciclos_facturacion`) y es lo que determina las fechas de emisión y vencimiento de cada recibo.

---

## 2. Estructura de un recibo

El cálculo sigue la normativa tributaria de SUNAT (IGV del 18%) y las reglas de protección al usuario de Osiptel.

| # | Concepto | Qué es |
|---|---|---|
| 1 | **Cargo fijo** | La tarifa plana del plan, cobrada por adelantado para el periodo en curso |
| 2 | **Consumo adicional tasado** | Lo que excede el plan: datos fuera de paquete, minutos a números especiales, roaming internacional. Sale de los CDR que emite la red |
| 3 | **Descuentos** | Bonificaciones comerciales: portabilidad, campañas de retención |
| 4 | **Subtotal** | `cargo fijo + consumo adicional − descuentos` |
| 5 | **IGV** | `subtotal × 0.18` |
| 6 | **Total emitido** | `subtotal + IGV` |
| 7 | **Notas de crédito** | Lo que se devuelve cuando un reclamo procede |
| 8 | **Neto facturado** | `total emitido − notas de crédito`. Es el ingreso que el operador realmente reconoce |

*Implementado y verificado* — el generador aplica esta cadena recibo a recibo, y [`tests/test_pipeline.py`](../tests/test_pipeline.py) comprueba sobre los 52 066 recibos que el subtotal, el IGV, el total y el neto cuadran con una tolerancia de S/ 0.05. Si alguna vez dejan de cuadrar, la prueba falla.

---

## 3. De dónde salen los descuadres

Un **CDR** (*Call Detail Record*) es el registro que la red genera por cada evento facturable: una llamada, una sesión de datos, un uso de roaming. La tasación convierte esos eventos en soles, y el resultado debería ser exactamente el consumo adicional que aparece en el recibo.

Cuando no coincide, hay una **fuga de ingreso**: el cliente reclama, el área revisa el detalle, y si el reclamo procede se emite una nota de crédito. El ingreso emitido se pierde.

*Implementado* — el generador marca un 1.5% de los recibos con descuadre (`es_anomalia_conciliacion = 1`), y en el 85% de esos casos genera además el reclamo correspondiente. Esa inyección controlada es el insumo de la página de auditoría del tablero: sin ella no habría nada que auditar.

Los cinco tipos de incidencia que modela:

| Tipo | Qué alega el cliente |
|---|---|
| `SOBREFACTURACION_DATOS` | Descuadre entre el consumo facturado y los CDR de datos tasados |
| `COBRO_NO_RECONOCIDO` | No reconoce el cargo adicional; se contrasta contra los CDR del periodo |
| `ERROR_TASACION_VOZ` | Diferencia en los segundos de voz tasados frente al detalle de llamadas |
| `PROMOCION_NO_APLICADA` | Una promoción vigente del plan no se descontó en el ciclo |
| `ROAMING_NO_RECONOCIDO` | Eventos de roaming sin evidencia de uso en el detalle de CDR |

---

## 4. Qué vigila el área de post-facturación

Las tres funciones del rol que el proyecto traduce a indicadores:

**Auditoría de conciliación.** Cruzar los CDR tasados contra el monto de consumo adicional de cada recibo y marcar los que no cuadran.
*Implementado* — [`src/etl_pipeline.py`](../src/etl_pipeline.py) hace el cruce y calcula la tasa de error por ciclo. La versión en PL/SQL del mismo control está en [`sql/02_stored_procedures.sql`](../sql/02_stored_procedures.sql) (`sp_auditar_conciliacion_ciclo`).

**Detección preventiva de fugas.** Identificar consumos que se desvían del comportamiento histórico del propio cliente —por encima de **2.5×** su promedio móvil de los 3 periodos anteriores— antes de que se conviertan en reclamo.
*Solo en SQL* — está escrito en [`sql/03_analytical_queries.sql`](../sql/03_analytical_queries.sql) (caso 2), pero el pipeline en Python **no lo replica**: detecta los descuadres conciliando contra CDR, no comparando contra la línea base del cliente.

**Distribución del cierre.** Entregar los reportes operativos del cierre a la jefatura de operaciones a primera hora.
*Contexto de dominio* — el proyecto genera el reporte ([`data/Reporte_Operacional_PostFacturacion.xlsx`](../src/etl_pipeline.py)), pero no programa ni distribuye nada: no hay scheduler ni envío automatizado.

---

## 5. Cómo se traducen estas reglas al tablero

| Regla de negocio | Dónde se ve |
|---|---|
| Composición del recibo (cargo fijo, adicional, notas de crédito) | Medidas de *Core Facturación* → página **Resumen ejecutivo** |
| Descuadres de tasación y tipos de incidencia | Medida `Tasa Error Tasación %` → página **Auditoría de tasación** |
| Envejecimiento de la cartera por ciclo y región | Medidas `Cartera en Mora` y `Promedio Días Mora` → página **Cobranza y mora** |

El detalle de las medidas y de cada visual está en [`powerbi/README.md`](../powerbi/README.md).

---

> **Recordatorio.** Los datos son sintéticos. Estas reglas son un modelo razonable del dominio, no la operativa documentada de ninguna empresa concreta, y las cifras que produce el generador no son extrapolables a ningún operador real.
