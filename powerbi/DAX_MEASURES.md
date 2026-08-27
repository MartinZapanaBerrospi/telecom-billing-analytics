# 📊 Biblioteca de Medidas DAX para Power BI
### Proyecto: Telecom Billing & Revenue Assurance Analytics

Estas medidas están diseñadas bajo el esquema de estrella dimensional para su uso directo en Power BI Desktop.

---

### 1. Métricas de Facturación Core
```dax
-- Total Facturación Bruta Emitida
Facturacion Total = 
SUM(fact_facturas_emitidas[monto_total])

-- Total Cargo Fijo
Total Cargo Fijo = 
SUM(fact_facturas_emitidas[monto_cargo_fijo])

-- Total Consumo Adicional (Tráfico Excedente / Roaming)
Total Consumo Adicional = 
SUM(fact_facturas_emitidas[monto_consumo_extra])

-- Total Notas de Crédito y Ajustes Reconocidos
Total Ajustes NC = 
SUM(fact_facturas_emitidas[monto_ajustes])

-- Facturación Neta Real
Facturacion Neta = 
[Facturacion Total] - [Total Ajustes NC]
```

---

### 2. Time Intelligence (Variación Mes a Mes - MoM)
```dax
-- Facturación Mes Anterior
Facturacion Mes Anterior = 
CALCULATE(
    [Facturacion Total],
    DATEADD(dim_calendario[Fecha], -1, MONTH)
)

-- Crecimiento Absoluto MoM
Delta Facturacion MoM = 
[Facturacion Total] - [Facturacion Mes Anterior]

-- Porcentaje de Variación MoM %
Variacion MoM % = 
DIVIDE(
    [Delta Facturacion MoM],
    [Facturacion Mes Anterior],
    0
)
```

---

### 3. KPIs de Soporte Operacional y Calidad de Facturación
```dax
-- Tasa de Ajuste / Error de Facturación %
Tasa Error Facturacion % = 
DIVIDE(
    [Total Ajustes NC],
    [Facturacion Total],
    0
)

-- Recaudación Cobrada Efectiva
Monto Recaudado = 
CALCULATE(
    [Facturacion Total],
    fact_facturas_emitidas[estado_factura] = "PAGADA"
)

-- Tasa de Cobranza Operacional %
Efectividad Cobranza % = 
DIVIDE(
    [Monto Recaudado],
    [Facturacion Total],
    0
)

-- Cartera Vencida (Revenue at Risk)
Monto en Mora = 
CALCULATE(
    [Facturacion Total],
    fact_facturas_emitidas[estado_factura] = "VENCIDA"
)

-- Promedio de Días de Mora en Cuentas por Cobrar
Promedio Dias Mora = 
AVERAGEX(
    FILTER(fact_facturas_emitidas, fact_facturas_emitidas[estado_factura] = "VENCIDA"),
    fact_facturas_emitidas[dias_mora]
)
```
