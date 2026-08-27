# 📡 Telecom Billing & Revenue Assurance Analytics Pipeline

[![Oracle PL/SQL](https://img.shields.io/badge/Oracle-PL%2FSQL-F80000?style=for-the-badge&logo=oracle&logoColor=white)](https://www.oracle.com/database/)
[![Python](https://img.shields.io/badge/Python-3.14%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Power BI](https://img.shields.io/badge/Power_BI-DAX_%26_Modeling-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)](https://powerbi.microsoft.com/)
[![Excel VBA](https://img.shields.io/badge/MS_Excel-Operational_Reporting-217346?style=for-the-badge&logo=microsoftexcel&logoColor=white)](https://www.microsoft.com/excel)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=for-the-badge)](LICENSE)

> Solución integral de **Ingeniería de Datos, Analítica Operacional y Revenue Assurance** para la auditoría, conciliación y monitoreo de ciclos de facturación masiva en el sector de Telecomunicaciones (Postpago Móvil, Fibra FTTH y Corporativo).

---

## 🎯 Contexto & Problema de Negocio

En empresas de telecomunicaciones (como Claro / América Móvil), la emisión de facturación involucra millones de registros de tráfico (**CDRs**), múltiples ciclos operativos (`C01`, `C15`, `C28`) y reglas tributarias complejas. 

Un error en la aplicación de descuentos o desfase en la tasación de consumos adicionales genera:
1. **Revenue Leakage:** Pérdida no percibida de ingresos legítimos.
2. **Sobrefacturación y Reclamos:** Fricción con clientes y sanciones regulatorias (Osiptel).
3. **Descuadres Operativos:** Retrasos en la distribución de reportes a la jefatura de post facturación.

Este repositorio implementa una arquitectura robusta para **conciliar, auditar y visualizar métricas operativas de facturación en tiempo récord**.

---

## 🏗️ Arquitectura de la Solución

```
+---------------------+     +-----------------------+     +-----------------------+
|  Fuentes de Datos   | --> |   Oracle Database     | --> |   Python ETL Pipeline |
|  - CDRs de Red      |     |   - DDL Star Schema   |     |   - Conciliación masiva|
|  - Clientes / Planes|     |   - Packages PL/SQL   |     |   - Auditoría de Mora |
|  - Ciclos C01/15/28 |     |   - Window Functions  |     |   - Reporte Excel Auto|
+---------------------+     +-----------+-----------+     +-----------+-----------+
                                        |                                 |
                                        v                                 v
                            +-----------------------------------------------------+
                            |             Power BI Analytics Dashboard            |
                            |   - KPIs de Facturación, Recaudación y Morosidad   |
                            |   - Control de Ajustes y Notas de Crédito           |
                            |   - Análisis Temporal MoM (Month-over-Month)       |
                            +-----------------------------------------------------+
```

---

## 📂 Estructura del Repositorio

```
telecom-billing-analytics/
├── sql/
│   ├── 01_schema_ddl.sql          # DDL Oracle: Modelo relacional dimensional
│   ├── 02_stored_procedures.sql   # Packages y Procedimientos PL/SQL de auditoría
│   ├── 03_analytical_queries.sql  # Queries avanzadas (Window Functions, CTEs, MoM)
│   └── 04_views_reporting.sql     # Vistas para consumo directo desde BI
├── src/
│   ├── generator.py               # Generador de datos sintéticos realistas (+20k facturas)
│   └── etl_pipeline.py            # Pipeline de control de calidad y generación de reportes
├── powerbi/
│   ├── DAX_MEASURES.md            # Biblioteca completa de fórmulas DAX operativas
│   └── DATA_MODEL_GUIDE.md        # Especificación del modelo en estrella (Star Schema)
├── docs/
│   └── BUSINESS_LOGIC.md          # Lógica de ciclos de facturación telco en Perú
├── requirements.txt
└── README.md
```

---

## ⚡ Consultas Analíticas Destacadas (PL/SQL)

### 1. Evolución Temporal y Variación Mensual (MoM)
```sql
WITH metricas_mensuales AS (
    SELECT 
        periodo_facturacion,
        SUM(monto_total) AS facturacion_bruta,
        SUM(monto_ajustes) AS total_ajustes_nc,
        SUM(monto_total - monto_ajustes) AS facturacion_neta
    FROM fact_facturas_emitidas
    GROUP BY periodo_facturacion
)
SELECT 
    periodo_facturacion,
    facturacion_neta,
    LAG(facturacion_neta, 1) OVER (ORDER BY periodo_facturacion) AS facturacion_mes_ant,
    ROUND(
        (facturacion_neta - LAG(facturacion_neta, 1) OVER (ORDER BY periodo_facturacion)) 
        / NULLIF(LAG(facturacion_neta, 1) OVER (ORDER BY periodo_facturacion), 0) * 100, 2
    ) AS variacion_pct_mom
FROM metricas_mensuales;
```

### 2. Detección de Desviaciones Atípicas de Consumo
```sql
WITH baseline_cliente AS (
    SELECT 
        f.id_cliente,
        c.nombre_completo,
        f.periodo_facturacion,
        f.monto_consumo_extra,
        AVG(f.monto_consumo_extra) OVER (
            PARTITION BY f.id_cliente 
            ORDER BY f.fecha_emision 
            ROWS BETWEEN 3 PRECEDING AND 1 PRECEDING
        ) AS promedio_historico_extra
    FROM fact_facturas_emitidas f
    JOIN dim_clientes c ON f.id_cliente = c.id_cliente
)
SELECT *
FROM baseline_cliente
WHERE monto_consumo_extra > (promedio_historico_extra * 2.5);
```

---

## 🚀 Cómo Ejecutar el Proyecto

### 1. Clonar el repositorio
```bash
git clone https://github.com/MartinZapanaBerrospi/telecom-billing-analytics.git
cd telecom-billing-analytics
```

### 2. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 3. Generar dataset y ejecutar el Pipeline ETL
```bash
python src/generator.py
python src/etl_pipeline.py
```
El reporte ejecutivo en Excel con análisis de ciclos e incidencias se generará automáticamente en `data/Reporte_Operacional_PostFacturacion.xlsx`.

---

## 👨‍💻 Autor

**Martín Zapana Berrospi**
* 🎓 Bachiller en Ciencias (Matemática) & Estudiante de Ingeniería de Sistemas (8vo Ciclo) — **Universidad Nacional de Ingeniería (UNI)**
* 💼 LinkedIn: [martin-eduardo-zapana-berrospi](https://www.linkedin.com/in/martin-eduardo-zapana-berrospi/)
* 🌐 Portafolio: [martinzapana.com](https://martinzapana.com)
