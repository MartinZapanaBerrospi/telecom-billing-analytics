-- ============================================================================
-- PROYECTO: Telecom Billing & Revenue Assurance Analytics
-- AUTOR: Martín Zapana Berrospi
-- DESCRIPCIÓN: Procedimientos Almacenados y Packages en PL/SQL (Oracle)
-- ============================================================================

CREATE OR REPLACE PACKAGE pkg_soporte_post_facturacion AS
    -- Auditoría de conciliación entre consumos tasados y montos facturados
    PROCEDURE sp_auditar_conciliacion_ciclo (
        p_periodo        IN VARCHAR2,
        p_id_ciclo       IN NUMBER,
        p_total_auditados OUT NUMBER,
        p_total_descuadres OUT NUMBER
    );
    
    -- Procedimiento para aplicar nota de crédito / ajuste autorizado
    PROCEDURE sp_aplicar_ajuste_factura (
        p_id_ajuste      IN NUMBER,
        p_usuario        IN VARCHAR2,
        p_resultado      OUT VARCHAR2
    );
END pkg_soporte_post_facturacion;
/

CREATE OR REPLACE PACKAGE BODY pkg_soporte_post_facturacion AS

    PROCEDURE sp_auditar_conciliacion_ciclo (
        p_periodo         IN VARCHAR2,
        p_id_ciclo        IN NUMBER,
        p_total_auditados OUT NUMBER,
        p_total_descuadres OUT NUMBER
    ) IS
        v_auditados   NUMBER := 0;
        v_descuadres  NUMBER := 0;
        
        -- Cursor con cálculo analítico de discrepancias
        CURSOR cur_facturas IS
            SELECT f.id_factura,
                   f.id_cliente,
                   f.monto_cargo_fijo,
                   f.monto_consumo_extra,
                   NVL(SUM(c.costo_tasado), 0) AS consumo_cdr_real,
                   (f.monto_cargo_fijo + f.monto_consumo_extra - f.monto_descuentos) AS subtotal_calculado,
                   f.subtotal AS subtotal_registrado
            FROM fact_facturas_emitidas f
            LEFT JOIN fact_consumos_cdr c 
                   ON f.id_cliente = c.id_cliente 
                  AND f.periodo_facturacion = c.periodo_facturacion
                  AND c.es_adicional = 'S'
            WHERE f.periodo_facturacion = p_periodo
              AND f.id_ciclo = p_id_ciclo
            GROUP BY f.id_factura, f.id_cliente, f.monto_cargo_fijo, 
                     f.monto_consumo_extra, f.monto_descuentos, f.subtotal;
    BEGIN
        FOR rec IN cur_facturas LOOP
            v_auditados := v_auditados + 1;
            
            -- Validación de integridad matemática y tasación
            IF ABS(rec.monto_consumo_extra - rec.consumo_cdr_real) > 0.05 OR 
               ABS(rec.subtotal_calculado - rec.subtotal_registrado) > 0.05 THEN
               
                v_descuadres := v_descuadres + 1;
                
                -- Se marca la factura en estado de revisión si hay discrepancia
                UPDATE fact_facturas_emitidas
                SET estado_factura = 'EN_RECLAMO'
                WHERE id_factura = rec.id_factura
                  AND estado_factura = 'EMITIDA';
            END IF;
        END LOOP;
        
        COMMIT;
        p_total_auditados := v_auditados;
        p_total_descuadres := v_descuadres;
        
    EXCEPTION
        WHEN OTHERS THEN
            ROLLBACK;
            p_total_auditados := 0;
            p_total_descuadres := -1;
            RAISE_APPLICATION_ERROR(-20001, 'Error en auditoria de ciclo: ' || SQLERRM);
    END sp_auditar_conciliacion_ciclo;

    PROCEDURE sp_aplicar_ajuste_factura (
        p_id_ajuste  IN NUMBER,
        p_usuario    IN VARCHAR2,
        p_resultado  OUT VARCHAR2
    ) IS
        v_id_factura      NUMBER;
        v_monto_reconocido NUMBER(10,2);
        v_subtotal        NUMBER(10,2);
        v_nuevo_subtotal  NUMBER(10,2);
        v_nuevo_igv       NUMBER(10,2);
        v_nuevo_total     NUMBER(10,2);
    BEGIN
        -- Obtener datos del ajuste aprobado
        SELECT id_factura, monto_reconocido
        INTO v_id_factura, v_monto_reconocido
        FROM fact_ajustes_reclamos
        WHERE id_ajuste = p_id_ajuste
          AND estado_reclamo = 'PROCEDE';
          
        -- Actualizar factura
        SELECT subtotal INTO v_subtotal
        FROM fact_facturas_emitidas
        WHERE id_factura = v_id_factura;
        
        v_nuevo_subtotal := GREATEST(0, v_subtotal - v_monto_reconocido);
        v_nuevo_igv      := ROUND(v_nuevo_subtotal * 0.18, 2);
        v_nuevo_total    := v_nuevo_subtotal + v_nuevo_igv;
        
        UPDATE fact_facturas_emitidas
        SET monto_ajustes = monto_ajustes + v_monto_reconocido,
            subtotal      = v_nuevo_subtotal,
            monto_igv     = v_nuevo_igv,
            monto_total   = v_nuevo_total,
            estado_factura = CASE WHEN estado_factura = 'EN_RECLAMO' THEN 'EMITIDA' ELSE estado_factura END
        WHERE id_factura = v_id_factura;
        
        COMMIT;
        p_resultado := 'SUCCESS: Ajuste aplicado correctamente a la factura #' || v_id_factura;
        
    EXCEPTION
        WHEN NO_DATA_FOUND THEN
            p_resultado := 'ERROR: Ajuste no encontrado o no tiene estado PROCEDE.';
        WHEN OTHERS THEN
            ROLLBACK;
            p_resultado := 'ERROR: ' || SQLERRM;
    END sp_aplicar_ajuste_factura;

END pkg_soporte_post_facturacion;
/
