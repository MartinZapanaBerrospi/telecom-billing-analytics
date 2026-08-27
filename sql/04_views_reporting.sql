-- ============================================================================
-- PROYECTO: Telecom Billing & Revenue Assurance Analytics
-- AUTOR: Martín Zapana Berrospi
-- DESCRIPCIÓN: Vistas SQL para consumo directo desde Power BI y Excel
-- ============================================================================

-- ----------------------------------------------------------------------------
-- VISTA 1: TABLERO GERENCIAL DE FACTURACIÓN Y REVENUE ASSURANCE
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_kpi_gerencial_facturacion AS
SELECT 
    f.periodo_facturacion,
    cic.codigo_ciclo,
    cli.segmento_cliente,
    cli.region,
    p.tipo_servicio,
    p.nombre_plan,
    COUNT(f.id_factura) AS cantidad_facturas,
    SUM(f.monto_cargo_fijo) AS total_cargo_fijo,
    SUM(f.monto_consumo_extra) AS total_adicionales,
    SUM(f.monto_descuentos) AS total_descuentos,
    SUM(f.monto_ajustes) AS total_notas_credito,
    SUM(f.subtotal) AS subtotal_neto,
    SUM(f.monto_igv) AS total_igv,
    SUM(f.monto_total) AS monto_total_facturado,
    SUM(CASE WHEN f.estado_factura = 'PAGADA' THEN f.monto_total ELSE 0 END) AS monto_pagado,
    SUM(CASE WHEN f.estado_factura = 'VENCIDA' THEN f.monto_total ELSE 0 END) AS monto_vencido,
    SUM(CASE WHEN f.estado_factura = 'EN_RECLAMO' THEN f.monto_total ELSE 0 END) AS monto_en_disputa
FROM fact_facturas_emitidas f
JOIN dim_clientes cli ON f.id_cliente = cli.id_cliente
JOIN dim_planes p ON f.id_plan = p.id_plan
JOIN dim_ciclos_facturacion cic ON f.id_ciclo = cic.id_ciclo
GROUP BY f.periodo_facturacion, cic.codigo_ciclo, cli.segmento_cliente, cli.region, p.tipo_servicio, p.nombre_plan;

-- ----------------------------------------------------------------------------
-- VISTA 2: MONITOR DE DISPUTAS Y RECLAMOS DE POST-FACTURACIÓN
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_monitor_reclamos_operativos AS
SELECT 
    r.id_ajuste,
    r.numero_reclamo,
    r.fecha_registro,
    r.tipo_incidencia,
    r.monto_reclamado,
    r.monto_reconocido,
    r.estado_reclamo,
    r.usuario_analista,
    cli.id_cliente,
    cli.nombre_completo AS cliente,
    cli.segmento_cliente,
    cli.region,
    f.numero_recibo,
    f.periodo_facturacion,
    f.monto_total AS monto_factura_original,
    ROUND((r.monto_reconocido / NULLIF(f.monto_total, 0)) * 100, 2) AS pct_ajuste_sobre_factura
FROM fact_ajustes_reclamos r
JOIN fact_facturas_emitidas f ON r.id_factura = f.id_factura
JOIN dim_clientes cli ON r.id_cliente = cli.id_cliente;
