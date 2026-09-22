-- ============================================================================
-- PROYECTO: Telecom Billing & Revenue Assurance Analytics
-- AUTOR: Martín Zapana Berrospi
-- DESCRIPCIÓN: Consultas Analíticas Avanzadas con Window Functions y CTEs
-- PREPARACIÓN: Casos reales de prueba técnica y reporting operacional
-- ============================================================================

-- ----------------------------------------------------------------------------
-- CASO 1: ANÁLISIS DE EVOLUCIÓN MENSUAL Y VARIACIÓN MoM (Month-over-Month)
-- Usa LAG() y ratios porcentuales sobre emisión de facturación
-- ----------------------------------------------------------------------------
WITH metricas_mensuales AS (
    SELECT 
        periodo_facturacion,
        COUNT(id_factura) AS total_facturas,
        SUM(monto_cargo_fijo) AS total_cargo_fijo,
        SUM(monto_consumo_extra) AS total_adicionales,
        SUM(monto_total) AS facturacion_bruta,
        SUM(monto_ajustes) AS total_ajustes_nc,
        SUM(monto_total - monto_ajustes) AS facturacion_neta
    FROM fact_facturas_emitidas
    GROUP BY periodo_facturacion
)
SELECT 
    periodo_facturacion,
    total_facturas,
    facturacion_neta,
    LAG(facturacion_neta, 1) OVER (ORDER BY periodo_facturacion) AS facturacion_mes_anterior,
    ROUND(
        (facturacion_neta - LAG(facturacion_neta, 1) OVER (ORDER BY periodo_facturacion)) 
        / NULLIF(LAG(facturacion_neta, 1) OVER (ORDER BY periodo_facturacion), 0) * 100, 
        2
    ) AS variacion_pct_mom,
    ROUND(total_ajustes_nc / NULLIF(facturacion_bruta, 0) * 100, 2) AS tasa_ajuste_error_pct
FROM metricas_mensuales
ORDER BY periodo_facturacion DESC;


-- ----------------------------------------------------------------------------
-- CASO 2: DETECCIÓN DE ANOMALÍAS Y CLIENTES CON CONSUMO ATÍPICO (> 2.5x PROMEDIO)
-- Usa AVG() OVER (PARTITION BY...) y ROW_NUMBER() para ranking de desviaciones
-- ----------------------------------------------------------------------------
WITH baseline_cliente AS (
    SELECT 
        f.id_factura,
        f.id_cliente,
        c.nombre_completo,
        c.segmento_cliente,
        p.nombre_plan,
        f.periodo_facturacion,
        f.monto_consumo_extra,
        AVG(f.monto_consumo_extra) OVER (
            PARTITION BY f.id_cliente 
            ORDER BY f.fecha_emision 
            ROWS BETWEEN 3 PRECEDING AND 1 PRECEDING
        ) AS promedio_historico_extra,
        ROW_NUMBER() OVER (
            PARTITION BY f.periodo_facturacion 
            ORDER BY f.monto_consumo_extra DESC
        ) AS ranking_gasto_adicional
    FROM fact_facturas_emitidas f
    JOIN dim_clientes c ON f.id_cliente = c.id_cliente
    JOIN dim_planes p ON f.id_plan = p.id_plan
)
SELECT 
    periodo_facturacion,
    id_cliente,
    nombre_completo,
    segmento_cliente,
    nombre_plan,
    monto_consumo_extra,
    ROUND(promedio_historico_extra, 2) AS promedio_historico_extra,
    ROUND(monto_consumo_extra / NULLIF(promedio_historico_extra, 0), 2) AS ratio_desviacion,
    ranking_gasto_adicional
FROM baseline_cliente
WHERE monto_consumo_extra > 50.00
  AND (monto_consumo_extra > (promedio_historico_extra * 2.5) OR promedio_historico_extra IS NULL)
ORDER BY periodo_facturacion DESC, monto_consumo_extra DESC;


-- ----------------------------------------------------------------------------
-- CASO 3: REVENUE LEAKAGE & TOP MOTIVOS DE RECLAMO EN POST FACTURACIÓN
-- Agregación multidimensional con DENSE_RANK()
-- ----------------------------------------------------------------------------
SELECT 
    r.tipo_incidencia,
    COUNT(r.id_ajuste) AS total_reclamos,
    SUM(r.monto_reclamado) AS monto_total_reclamado,
    SUM(r.monto_reconocido) AS monto_total_devuelto,
    ROUND(SUM(r.monto_reconocido) / NULLIF(SUM(r.monto_reclamado), 0) * 100, 2) AS efectividad_devolucion_pct,
    DENSE_RANK() OVER (ORDER BY SUM(r.monto_reconocido) DESC) AS ranking_impacto_financiero
FROM fact_ajustes_reclamos r
GROUP BY r.tipo_incidencia
ORDER BY ranking_impacto_financiero;


-- ----------------------------------------------------------------------------
-- CASO 4: CONTROL DE CIERRES OPERACIONALES POR CICLO (C01, C15, C28)
-- Valida porcentaje de morosidad y cumplimiento de cobro a fecha
-- ----------------------------------------------------------------------------
SELECT 
    c.codigo_ciclo,
    c.descripcion AS descripcion_ciclo,
    f.periodo_facturacion,
    COUNT(f.id_factura) AS total_recibos_emitidos,
    SUM(f.monto_total) AS monto_total_emitido,
    SUM(CASE WHEN f.estado_factura = 'PAGADA' THEN f.monto_total ELSE 0 END) AS monto_recaudado,
    SUM(CASE WHEN f.estado_factura = 'VENCIDA' THEN f.monto_total ELSE 0 END) AS monto_en_mora,
    ROUND(
        SUM(CASE WHEN f.estado_factura = 'PAGADA' THEN 1 ELSE 0 END) / COUNT(f.id_factura) * 100, 
        2
    ) AS tasa_cobranza_pct,
    ROUND(AVG(f.dias_mora), 1) AS promedio_dias_mora
FROM fact_facturas_emitidas f
JOIN dim_ciclos_facturacion c ON f.id_ciclo = c.id_ciclo
GROUP BY c.codigo_ciclo, c.descripcion, f.periodo_facturacion
ORDER BY f.periodo_facturacion DESC, c.codigo_ciclo;
