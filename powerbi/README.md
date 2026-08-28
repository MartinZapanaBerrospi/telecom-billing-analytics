# 📊 Power BI & Semantic Modeling Architecture

Este directorio contiene las definiciones y recursos para la capa semántica de Business Intelligence en **Power BI Desktop** y **Power BI Project (.pbip)**.

---

## 🏗️ Modelo Dimensional (Star Schema)

El modelo está optimizado para consultas de alto rendimiento con relaciones de uno a varios (1:*) de dirección única:

```mermaid
erDiagram
    dim_clientes ||--o{ fact_facturas_emitidas : "1:N (id_cliente)"
    dim_planes ||--o{ fact_facturas_emitidas : "1:N (id_plan)"
    dim_ciclos_facturacion ||--o{ fact_facturas_emitidas : "1:N (id_ciclo)"
    fact_facturas_emitidas ||--o{ fact_ajustes_reclamos : "1:N (id_factura)"
    dim_clientes ||--o{ fact_consumos_cdr : "1:N (id_cliente)"
    dim_planes ||--o{ fact_consumos_cdr : "1:N (id_plan)"
```

---

## ⚡ Automatización con MCP (`powerbi-modeling-mcp`)

El servidor MCP permite manipular el modelo tabular local directamente mediante comandos automatizados:

1. **`connection_operations`**: Detecta automáticamente la sesión activa de Power BI Desktop (`localhost:<port>`).
2. **`relationship_operations`**: Despliega las relaciones dimensionales (1:N) entre hechos y dimensiones.
3. **`measure_operations`**: Crea y actualiza la biblioteca de medidas DAX (Facturación Neta, MoM, Tasa de Cobranza, Cartera Vencida).
4. **`calendar_operations`**: Genera la dimensión de tiempo para inteligencia temporal.

---

## 🚀 Flujo de Trabajo Recomendado

1. Abrir **Power BI Desktop** e importar las tablas de `data/` (o conectar al SQLite `data/telecom_analytics.db`).
2. Guardar el archivo como **Power BI Project (`.pbip`)** en este directorio.
3. Usar el MCP para desplegar medidas DAX y relaciones automáticamente.
