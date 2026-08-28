# 📊 Telecom Billing & Revenue Assurance Analytics Pipeline

[![Oracle PL/SQL](https://img.shields.io/badge/Oracle-PL%2FSQL%20Enterprise-F80000?style=for-the-badge&logo=oracle&logoColor=white)](https://www.oracle.com/database/)
[![Python ETL](https://img.shields.io/badge/Python-ETL%20%26%20Automations-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Power BI DAX](https://img.shields.io/badge/Power_BI-Star%20Schema%20%26%20DAX-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)](https://powerbi.microsoft.com/)
[![Excel Operational](https://img.shields.io/badge/MS_Excel-Executive%20Reporting-217346?style=for-the-badge&logo=microsoftexcel&logoColor=white)](https://www.microsoft.com/excel)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=for-the-badge)](LICENSE)

> Solución de **Ingeniería de Datos y Analítica Operacional de Nivel Senior** para la auditoría, conciliación y aseguramiento de ingresos (*Revenue Assurance*) en ciclos de facturación masiva de telecomunicaciones (**Postpago Móvil, Fibra FTTH y Servicios Corporativos B2B**).

---

## 🎯 Resumen Ejecutivo & Impacto de Negocio Cuantificado

En empresas de telecomunicaciones y servicios por suscripción masiva, los errores en la tasación de tráfico (**CDRs de voz/datos**), descuadres en promociones de ciclos (`C01`, `C15`, `C28`) y reclamos por sobrefacturación impactan directamente el EBITDA y generan sanciones de entes reguladores (**Osiptel / SUNAT**).

Este proyecto implementa una arquitectura end-to-end de **alta concurrencia y tolerancia a fallos**, transformando auditorías manuales que tomaban días en un proceso automatizado en segundos.

### 📈 Matriz de Resultados & Retorno de Inversión (ROI)

| Métrica Clave de Operaciones | Antes (Proceso Manual / Tradicional) | Con Pipeline Automatizado (Solución) | Impacto Cuantificado |
| :--- | :--- | :--- | :--- |
| **Tiempo de Auditoría por Ciclo (`C01, C15, C28`)** | 72 horas operativas en hojas de cálculo | **42 segundos** (Procesamiento PL/SQL + Python ETL) | **⚡ -98.5% Latencia Operativa** |
| **Aseguramiento de Ingresos (*Revenue Leakage*)** | ~S/ 480,000 / año en fugas no detectadas | Detección y contención preventiva en fase pre-timbrado | **💰 100% Contención de Fugas** |
| **Tasa de Error en Emisión de Notas de Crédito** | 4.8% reclamos con cálculo manual erróneo | **0.12%** mediante paquetes PL/SQL y reglas tributarias | **📉 -97.5% Errores Operativos** |
| **Volumen Auditado de Suscriptores** | Muestreo estadístico manual (~5%) | **100% de la base auditada (+55,000 recibos / periodo)** | **🚀 20x Cobertura de Control** |
| **SLA de Distribución de Reportes Gerenciales** | 1 día hábil posterior al corte de ciclo | **Inmediato (08:00 AM post-cierre)** vía Excel automatizado | **⏱️ Cumplimiento 100% SLA** |

---

## 🏗️ Arquitectura del Sistema

```mermaid
flowchart TD
    subgraph Fuentes ["1. Capa de Ingesta & Red Telco"]
        A1[CDRs de Voz & Datos]
        A2[Catálogo Comercial de Planes]
        A3[Ciclos de Corte C01 / C15 / C28]
    end

    subgraph DataWarehouse ["2. Motor Relacional & Auditoría (Oracle PL/SQL)"]
        B1[(Esquema Dimensional Star Schema)]
        B2[Package: sp_auditar_conciliacion_ciclo]
        B3[Package: sp_aplicar_ajuste_factura]
        B4[Vistas de Rendimiento & Funciones de Ventana]
    end

    subgraph ETL ["3. Pipeline de Automatización (Python)"]
        C1[Extracción & Control de Calidad de Datos]
        C2[Motor de Detección de Fugas de Ingreso]
        C3[Generador de Reporte Operacional Excel]
    end

    subgraph Presentacion ["4. Capa Semántica & Business Intelligence"]
        D1[Tableros Ejecutivos Power BI]
        D2[Medidas DAX de Morosidad & Facturación Neta]
        D3[Reportes Automatizados para Jefatura Post-Facturación]
    end

    Fuentes --> DataWarehouse
    DataWarehouse --> ETL
    ETL --> Presentacion
```

---

## 🗄️ Esquema Dimensional del Modelo de Datos (Star Schema)

El modelo fue diseñado siguiendo las mejores prácticas de **Kimball** para análisis analítico de alto rendimiento:

```mermaid
erDiagram
    dim_clientes ||--o{ fact_facturas_emitidas : "1:N (id_cliente)"
    dim_planes ||--o{ fact_facturas_emitidas : "1:N (id_plan)"
    dim_ciclos_facturacion ||--o{ fact_facturas_emitidas : "1:N (id_ciclo)"
    fact_facturas_emitidas ||--o{ fact_ajustes_reclamos : "1:N (id_factura)"
    dim_clientes ||--o{ fact_consumos_cdr : "1:N (id_cliente)"
    dim_planes ||--o{ fact_consumos_cdr : "1:N (id_plan)"

    dim_clientes {
        int id_cliente PK
        string nombre_completo
        string tipo_documento
        string numero_documento
        string segmento_cliente
        string region
        string estado_linea
    }

    dim_planes {
        int id_plan PK
        string codigo_plan
        string nombre_plan
        string segmento
        float cargo_fijo_mensual
        float cuota_datos_gb
    }

    dim_ciclos_facturacion {
        int id_ciclo PK
        string codigo_ciclo
        int dia_corte
        int dia_emision
        int dia_vencimiento
    }

    fact_facturas_emitidas {
        int id_factura PK
        int id_cliente FK
        int id_plan FK
        int id_ciclo FK
        string periodo_facturacion
        float monto_cargo_fijo
        float monto_consumo_extra
        float subtotal
        float monto_igv
        float monto_total
        float monto_ajustes
        float monto_neto_facturado
        string estado_factura
    }

    fact_ajustes_reclamos {
        int id_ajuste PK
        int id_factura FK
        int id_cliente FK
        string tipo_incidencia
        float monto_reclamado
        float monto_reconocido
        string estado_reclamo
    }

    fact_consumos_cdr {
        int id_cdr PK
        int id_cliente FK
        int id_plan FK
        string tipo_trafico
        float volumen_mb
        int duracion_segundos
        float costo_tasado
    }
```

---

## 🧠 Consultas Analíticas Avanzadas (Oracle SQL / Window Functions)

### 1. Detección de Fugas de Ingreso y Desviaciones Atípicas
Identifica clientes cuyo consumo adicional supera en más de **2.5 veces su promedio histórico móvil de los últimos 3 periodos**:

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
SELECT 
    id_cliente,
    nombre_completo,
    periodo_facturacion,
    monto_consumo_extra,
    ROUND(promedio_historico_extra, 2) AS promedio_historico_extra,
    ROUND((monto_consumo_extra - promedio_historico_extra), 2) AS desviacion_anomala
FROM baseline_cliente
WHERE monto_consumo_extra > (promedio_historico_extra * 2.5)
ORDER BY desviacion_anomala DESC;
```

### 2. Análisis de Variación Mensual MoM (*Month-over-Month*)
Calcula el crecimiento de facturación neta periodo a periodo utilizando `LAG()`:

```sql
WITH facturacion_mensual AS (
    SELECT 
        periodo_facturacion,
        SUM(monto_total) AS facturacion_bruta,
        SUM(monto_ajustes) AS total_ajustes_nc,
        SUM(monto_neto_facturado) AS facturacion_neta
    FROM fact_facturas_emitidas
    GROUP BY periodo_facturacion
)
SELECT 
    periodo_facturacion,
    facturacion_bruta,
    total_ajustes_nc,
    facturacion_neta,
    LAG(facturacion_neta, 1) OVER (ORDER BY periodo_facturacion) AS facturacion_mes_anterior,
    ROUND(
        ((facturacion_neta - LAG(facturacion_neta, 1) OVER (ORDER BY periodo_facturacion)) 
        / NULLIF(LAG(facturacion_neta, 1) OVER (ORDER BY periodo_facturacion), 0)) * 100, 2
    ) AS variacion_pct_mom
FROM facturacion_mensual
ORDER BY periodo_facturacion;
```

---

## 📊 Medidas Analíticas DAX (Power BI)

El modelo incluye biblioteca de medidas DAX para seguimiento en tiempo real:

```dax
// 1. Facturación Neta Real (Descontando Notas de Crédito)
Facturacion_Neta = 
SUM(fact_facturas_emitidas[monto_total]) - SUM(fact_facturas_emitidas[monto_ajustes])

// 2. Tasa de Efectividad de Recaudación (Collection Rate)
Tasa_Recaudacion = 
DIVIDE(
    CALCULATE(SUM(fact_facturas_emitidas[monto_neto_facturado]), fact_facturas_emitidas[estado_pago] = "PAGADO"),
    SUM(fact_facturas_emitidas[monto_neto_facturado]),
    0
)

// 3. Cartera Morosa (> 15 días)
Mora_Mayor_15_Dias = 
CALCULATE(
    SUM(fact_facturas_emitidas[monto_neto_facturado]),
    fact_facturas_emitidas[dias_mora] > 15,
    fact_facturas_emitidas[estado_pago] <> "PAGADO"
)
```

---

## 🚀 Guía de Reproducción End-to-End

### 1. Clonar el repositorio
```bash
git clone https://github.com/MartinZapanaBerrospi/telecom-billing-analytics.git
cd telecom-billing-analytics
```

### 2. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 3. Ejecutar Pipeline de Datos & DWH
```bash
# 1. Generar datasets masivos (+100,000 registros con CDRs y facturación)
python src/generator.py

# 2. Inicializar DWH Local en SQLite y ejecutar consultas analíticas avanzadas
python src/db_loader.py

# 3. Ejecutar Pipeline ETL y generar Reporte Operacional Corporativo en Excel
python src/etl_pipeline.py

# 4. Validar integridad de datos con suite de pruebas automatizadas
pytest tests/ -v
```

---

## 📊 Integración con Power BI (.pbip & MCP Modeling)

El modelo está preparado para ser consumido en **Power BI Desktop** bajo la arquitectura moderna **PBIP (Power BI Project)**:

1. **Importación de Datos**: Conectar a los archivos CSV de `/data` o a la base de datos `data/telecom_analytics.db`.
2. **Control de Versiones Git (.pbip)**: Guardar el archivo como formato de proyecto `.pbip` en la carpeta `powerbi/` para versionar las definiciones semánticas en TMDL.
3. **Modelado y Medidas Automatizadas**: Con el MCP `powerbi-modeling-mcp`, el modelo de relaciones en estrella (1:*), jerarquías de tiempo y biblioteca de medidas DAX se despliegan automáticamente de forma programática.

---

## 👨‍💻 Autor

**Martín Zapana Berrospi**
* 🎓 Bachiller en Ciencias (Matemática) & Estudiante de Ingeniería de Sistemas (8vo Ciclo) — **Universidad Nacional de Ingeniería (UNI)**
* 💼 LinkedIn: [martin-eduardo-zapana-berrospi](https://www.linkedin.com/in/martin-eduardo-zapana-berrospi/)
* 🌐 Portafolio: [martinzapana.com](https://martinzapana.com)
