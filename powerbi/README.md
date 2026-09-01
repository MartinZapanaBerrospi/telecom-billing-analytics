# 📊 Power BI & Semantic Modeling Architecture

Este directorio contiene los recursos, definiciones del modelo semántico y el tema visual corporativo para **Power BI Desktop** y **Power BI Project (.pbip)**.

---

## 🎨 1. Tema Visual Corporativo (*Telecom Enterprise Theme*)

El archivo [TelecomEnterpriseTheme.json](file:///c:/Users/marzabe/GitHub/telecom-billing-analytics/powerbi/TelecomEnterpriseTheme.json) estandariza la identidad visual de todos los tableros del proyecto:

* **Paleta de Colores Oficial:**
  - 🔵 **Navy Telco (`#1B365D`):** Color institucional principal para barras y títulos.
  - 🟢 **Verde Esmeralda (`#00875A`):** Facturación Neta y Cobranzas efectivas.
  - 🔷 **Slate Blue (`#3B6E96`):** Líneas de tendencia y comparativas MoM.
  - 🔴 **Rojo Alerta (`#D9381E`):** Notas de crédito y fugas de ingreso.
  - 🟠 **Naranja Ámbar (`#E65100`):** Cartera morosa y cuentas vencidas.
* **Estilo de Tarjetas:** Fondos blancos con esquinas redondeadas (radio 8px), bordes sutiles y sombra suave sobre fondo `#F4F6F9`.

### ¿Cómo aplicar el tema en Power BI Desktop?
En la cinta superior de Power BI Desktop:
1. Ve a la pestaña **Ver** (*View*).
2. Haz clic en el desplegable de **Temas** $\rightarrow$ **Buscar temas** (*Browse for themes*).
3. Selecciona `powerbi/TelecomEnterpriseTheme.json`.

---

## 🏗️ 2. Modelo Dimensional (Star Schema)

El modelo está optimizado para consultas analíticas de alto rendimiento bajo la metodología de Kimball:

```mermaid
erDiagram
    dim_clientes ||--o{ fact_facturas_emitidas : "1:N (id_cliente)"
    dim_planes ||--o{ fact_facturas_emitidas : "1:N (id_plan)"
    dim_ciclos_facturacion ||--o{ fact_facturas_emitidas : "1:N (id_ciclo)"
    fact_facturas_emitidas ||--o{ fact_ajustes_reclamos : "1:N (id_factura - Inactivo)"
    dim_clientes ||--o{ fact_consumos_cdr : "1:N (id_cliente)"
    dim_planes ||--o{ fact_consumos_cdr : "1:N (id_plan)"
    dim_clientes ||--o{ fact_ajustes_reclamos : "1:N (id_cliente)"
    dim_calendario ||--o{ fact_facturas_emitidas : "1:N (fecha_emision)"
    dim_calendario ||--o{ fact_consumos_cdr : "1:N (fecha_hora_evento)"
```

---

## 📑 3. Composición de las 3 Pestañas Gerenciales

1. **📊 Resumen Ejecutivo:**
   - 5 Tarjetas KPI (`Facturación Total`, `Facturación Neta`, `Variación MoM %`, `Total Suscriptores`, `Efectividad Cobranza %`).
   - Gráfico de combinación (Línea + Columna) para evolución temporal por `dim_calendario[Periodo]`.
   - Gráfico de Donut por `dim_ciclos_facturacion[codigo_ciclo]`.
   - Gráfico de Barras por `dim_planes[segmento]`.
   - Tabla detallada por plan y tipo de servicio.

2. **🛡️ Revenue Assurance & Auditoría:**
   - 4 Tarjetas de control (`Tasa Error Tasación %`, `Total Notas Crédito`, `Total CDRs Tasados`, `Total Consumo Extra`).
   - Gráfico de columnas de consumo por tipo de tráfico de red (`fact_consumos_cdr[tipo_trafico]`).
   - Donut de distribución de motivos de reclamo (`fact_ajustes_reclamos[tipo_incidencia]`).
   - Tabla de auditoría operacional filtrada por `es_anomalia_conciliacion = 1`.

3. **💳 Cartera & Cobranzas:**
   - 3 Tarjetas financieras (`Monto Recaudado`, `Cartera en Mora`, `Promedio Días Mora`).
   - Ranking de cartera vencida por departamento (`dim_clientes[region]`).
   - Gráfico de columnas 100% apiladas de estado de cobro por ciclo (`PAGADA`, `PENDIENTE`, `VENCIDA`).
   - Matriz de riesgo crediticio por segmento de suscriptores.

---

## ⚡ 4. Control de Versiones con PBIP / TMDL

Al estar guardado como **Power BI Project (`.pbip`)**, todos los metadatos semánticos se versionan en Git:
* `telecom_analytics.SemanticModel/definition/tables/_Medidas.tmdl`: Contiene las 15 medidas DAX centralizadas.
* `telecom_analytics.SemanticModel/definition/tables/dim_calendario.tmdl`: Contiene el calendario de inteligencia temporal.
* `telecom_analytics.SemanticModel/definition/relationships.tmdl`: Contiene las relaciones activas e inactivas del modelo.
