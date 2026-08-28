-- ============================================================================
-- PROYECTO: Telecom Billing & Revenue Assurance Analytics
-- AUTOR: Martín Zapana Berrospi
-- DESCRIPCIÓN: Definición de Esquema de Base de Datos Relacional (Oracle DDL)
-- CONTEXTO: Facturación masiva y soporte operacional en Telecomunicaciones
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. TABLA DIMENSIONAL: CLIENTES
-- ----------------------------------------------------------------------------
CREATE TABLE dim_clientes (
    id_cliente           NUMBER(10)       NOT NULL,
    nombre_completo      VARCHAR2(150)    NOT NULL,
    tipo_documento       VARCHAR2(10)     NOT NULL, -- DNI, RUC, CE
    numero_documento     VARCHAR2(20)     NOT NULL,
    segmento_cliente     VARCHAR2(30)     NOT NULL, -- Masivo, Corporativo, Pyme
    region               VARCHAR2(50)     NOT NULL, -- Lima Centro, Lima Norte, Arequipa, etc.
    correo_electronico   VARCHAR2(120),
    telefono_contacto    VARCHAR2(20),
    id_plan_actual       NUMBER(6)        NOT NULL,
    id_ciclo             NUMBER(4)        NOT NULL,
    score_crediticio     NUMBER(4)        NOT NULL,
    fecha_alta           DATE             DEFAULT SYSDATE NOT NULL,
    estado_linea         VARCHAR2(20)     DEFAULT 'ACTIVO' NOT NULL, -- ACTIVO, SUSPENDIDO, CANCELADO
    
    CONSTRAINT pk_dim_clientes PRIMARY KEY (id_cliente),
    CONSTRAINT uk_cliente_doc UNIQUE (numero_documento),
    CONSTRAINT chk_cliente_segmento CHECK (segmento_cliente IN ('Masivo', 'Corporativo', 'Pyme')),
    CONSTRAINT chk_cliente_estado CHECK (estado_linea IN ('ACTIVO', 'SUSPENDIDO', 'CANCELADO'))
);

-- ----------------------------------------------------------------------------
-- 2. TABLA DIMENSIONAL: PLANES TARIFARIOS
-- ----------------------------------------------------------------------------
CREATE TABLE dim_planes (
    id_plan              NUMBER(6)        NOT NULL,
    codigo_plan          VARCHAR2(30)     NOT NULL,
    nombre_plan          VARCHAR2(100)    NOT NULL,
    segmento             VARCHAR2(40)     NOT NULL, -- Masivo Pospago, Premium Pospago, Residencial FTTH, B2B
    tipo_servicio        VARCHAR2(40)     NOT NULL, -- Móvil, Fijo Internet, Multi-servicio, Telefonía IP
    cargo_fijo_mensual   NUMBER(10, 2)    NOT NULL,
    cuota_datos_gb       NUMBER(6, 2)     DEFAULT 0 NOT NULL,
    minutos_voz          VARCHAR2(20)     DEFAULT 'Ilimitado' NOT NULL,
    tarifa_gb_adicional  NUMBER(8, 2)     DEFAULT 5.00 NOT NULL,
    vigente              CHAR(1)          DEFAULT 'S' NOT NULL,
    
    CONSTRAINT pk_dim_planes PRIMARY KEY (id_plan),
    CONSTRAINT uk_plan_codigo UNIQUE (codigo_plan),
    CONSTRAINT chk_plan_vigente CHECK (vigente IN ('S', 'N'))
);

-- ----------------------------------------------------------------------------
-- 3. TABLA DIMENSIONAL: CICLOS DE FACTURACIÓN
-- ----------------------------------------------------------------------------
CREATE TABLE dim_ciclos_facturacion (
    id_ciclo             NUMBER(4)        NOT NULL,
    codigo_ciclo         VARCHAR2(10)     NOT NULL, -- C01, C15, C28
    dia_corte            NUMBER(2)        NOT NULL, -- 1, 15, 28
    dia_emision          NUMBER(2)        NOT NULL,
    dias_gracia_venc     NUMBER(2)        DEFAULT 15 NOT NULL,
    descripcion          VARCHAR2(100)    NOT NULL,
    
    CONSTRAINT pk_dim_ciclos PRIMARY KEY (id_ciclo),
    CONSTRAINT uk_ciclo_codigo UNIQUE (codigo_ciclo),
    CONSTRAINT chk_ciclo_dia_corte CHECK (dia_corte BETWEEN 1 AND 31)
);

-- ----------------------------------------------------------------------------
-- 4. TABLA DE HECHOS: REGISTRO DE CONSUMOS (CDRs - Detail Records)
-- ----------------------------------------------------------------------------
CREATE TABLE fact_consumos_cdr (
    id_cdr               NUMBER(14)       NOT NULL,
    id_cliente           NUMBER(10)       NOT NULL,
    id_plan              NUMBER(6)        NOT NULL,
    fecha_hora_evento    TIMESTAMP        NOT NULL,
    tipo_trafico         VARCHAR2(30)     NOT NULL, -- DATOS_NACIONAL, VOZ_ONNET, VOZ_OFFNET, ROAMING
    volumen_mb           NUMBER(12, 3)    DEFAULT 0 NOT NULL,
    duracion_segundos    NUMBER(10)       DEFAULT 0 NOT NULL,
    es_adicional         CHAR(1)          DEFAULT 'N' NOT NULL,
    costo_tasado         NUMBER(10, 4)    DEFAULT 0.0000 NOT NULL,
    periodo_facturacion  VARCHAR2(7)      NOT NULL, -- Formato: YYYY-MM
    
    CONSTRAINT pk_fact_consumos_cdr PRIMARY KEY (id_cdr),
    CONSTRAINT fk_cdr_cliente FOREIGN KEY (id_cliente) REFERENCES dim_clientes (id_cliente),
    CONSTRAINT fk_cdr_plan FOREIGN KEY (id_plan) REFERENCES dim_planes (id_plan),
    CONSTRAINT chk_cdr_adicional CHECK (es_adicional IN ('S', 'N'))
);

-- ----------------------------------------------------------------------------
-- 5. TABLA DE HECHOS: FACTURAS EMITIDAS
-- ----------------------------------------------------------------------------
CREATE TABLE fact_facturas_emitidas (
    id_factura           NUMBER(12)       NOT NULL,
    numero_recibo        VARCHAR2(25)     NOT NULL, -- ej. F001-00045218
    id_cliente           NUMBER(10)       NOT NULL,
    id_plan              NUMBER(6)        NOT NULL,
    id_ciclo             NUMBER(4)        NOT NULL,
    periodo_facturacion  VARCHAR2(7)      NOT NULL, -- Formato: YYYY-MM
    fecha_emision        DATE             NOT NULL,
    fecha_vencimiento    DATE             NOT NULL,
    monto_cargo_fijo     NUMBER(10, 2)    NOT NULL,
    monto_consumo_extra  NUMBER(10, 2)    DEFAULT 0.00 NOT NULL,
    monto_descuentos     NUMBER(10, 2)    DEFAULT 0.00 NOT NULL,
    monto_ajustes        NUMBER(10, 2)    DEFAULT 0.00 NOT NULL,
    subtotal             NUMBER(10, 2)    NOT NULL,
    monto_igv            NUMBER(10, 2)    NOT NULL, -- 18% IGV Peru
    monto_total          NUMBER(10, 2)    NOT NULL,
    estado_factura       VARCHAR2(25)     DEFAULT 'EMITIDA' NOT NULL, -- EMITIDA, PAGADA, VENCIDA, EN_RECLAMO, ANULADA
    fecha_pago           DATE,
    dias_mora            NUMBER(5)        DEFAULT 0 NOT NULL,
    
    CONSTRAINT pk_fact_facturas PRIMARY KEY (id_factura),
    CONSTRAINT uk_factura_recibo UNIQUE (numero_recibo),
    CONSTRAINT fk_factura_cliente FOREIGN KEY (id_cliente) REFERENCES dim_clientes (id_cliente),
    CONSTRAINT fk_factura_plan FOREIGN KEY (id_plan) REFERENCES dim_planes (id_plan),
    CONSTRAINT fk_factura_ciclo FOREIGN KEY (id_ciclo) REFERENCES dim_ciclos_facturacion (id_ciclo),
    CONSTRAINT chk_factura_estado CHECK (estado_factura IN ('EMITIDA', 'PAGADA', 'VENCIDA', 'EN_RECLAMO', 'ANULADA'))
);

-- ----------------------------------------------------------------------------
-- 6. TABLA DE HECHOS: AJUSTES Y RECLAMOS DE POST FACTURACIÓN
-- ----------------------------------------------------------------------------
CREATE TABLE fact_ajustes_reclamos (
    id_ajuste            NUMBER(10)       NOT NULL,
    numero_reclamo       VARCHAR2(30)     NOT NULL,
    id_factura           NUMBER(12)       NOT NULL,
    id_cliente           NUMBER(10)       NOT NULL,
    fecha_registro       DATE             DEFAULT SYSDATE NOT NULL,
    tipo_incidencia      VARCHAR2(50)     NOT NULL, -- SOBREFACTURACION_DATOS, CARGO_DUPLICADO, DESCUENTO_OMITIDO, FALLA_SERVICIO
    monto_reclamado      NUMBER(10, 2)    NOT NULL,
    monto_reconocido     NUMBER(10, 2)    DEFAULT 0.00 NOT NULL,
    estado_reclamo       VARCHAR2(25)     DEFAULT 'EN_EVALUACION' NOT NULL, -- PROCEDE, IMPROCEDENTE, EN_EVALUACION
    usuario_analista     VARCHAR2(50)     NOT NULL,
    observaciones        VARCHAR2(300),
    
    CONSTRAINT pk_fact_ajustes PRIMARY KEY (id_ajuste),
    CONSTRAINT uk_reclamo_numero UNIQUE (numero_reclamo),
    CONSTRAINT fk_ajuste_factura FOREIGN KEY (id_factura) REFERENCES fact_facturas_emitidas (id_factura),
    CONSTRAINT fk_ajuste_cliente FOREIGN KEY (id_cliente) REFERENCES dim_clientes (id_cliente),
    CONSTRAINT chk_ajuste_estado CHECK (estado_reclamo IN ('PROCEDE', 'IMPROCEDENTE', 'EN_EVALUACION'))
);

-- ----------------------------------------------------------------------------
-- ÍNDICES OPERACIONALES PARA CONSULTAS MASIVAS
-- ----------------------------------------------------------------------------
CREATE INDEX idx_facturas_periodo_ciclo ON fact_facturas_emitidas (periodo_facturacion, id_ciclo);
CREATE INDEX idx_facturas_cliente ON fact_facturas_emitidas (id_cliente);
CREATE INDEX idx_facturas_estado ON fact_facturas_emitidas (estado_factura);
CREATE INDEX idx_cdr_cliente_periodo ON fact_consumos_cdr (id_cliente, periodo_facturacion);
CREATE INDEX idx_cdr_fecha ON fact_consumos_cdr (fecha_hora_evento);
CREATE INDEX idx_ajustes_tipo ON fact_ajustes_reclamos (tipo_incidencia, estado_reclamo);
