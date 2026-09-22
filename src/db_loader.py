"""Paso 2 del pipeline: carga el DWH en SQLite y corre las consultas analíticas.

Lee los CSV de `data/`, recrea `data/telecom_analytics.db` desde cero con el
esquema en estrella (claves foráneas declaradas) y ejecuta sobre él las
tres consultas de control, que imprime en consola como tablas:

    1. Evolución mensual y variación MoM  -> CTE + `LAG()`
    2. Revenue leakage por tipo de reclamo -> `DENSE_RANK()` por impacto
    3. Cierre operacional por ciclo de corte -> tasa de cobranza y días de mora

Requiere haber corrido antes `src/generator.py`.

Uso:
    python src/db_loader.py
"""

import os
import sys
import sqlite3
import pandas as pd
from tabulate import tabulate

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

def init_and_load_database():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    db_path = os.path.join(data_dir, "telecom_analytics.db")

    print("=" * 70)
    print(">> INICIALIZANDO Y POBLANDO DWH LOCAL EN SQLITE (telecom_analytics.db)")
    print("=" * 70)

    # Eliminar base previa si existe para recarga limpia
    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Habilitar soporte de llaves foráneas
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Crear Tablas Dimensionales y de Hechos
    cursor.executescript("""
    CREATE TABLE dim_ciclos_facturacion (
        id_ciclo INTEGER PRIMARY KEY,
        codigo_ciclo TEXT UNIQUE NOT NULL,
        dia_corte INTEGER NOT NULL,
        dia_emision INTEGER NOT NULL,
        dia_vencimiento INTEGER NOT NULL,
        descripcion TEXT NOT NULL
    );

    CREATE TABLE dim_planes (
        id_plan INTEGER PRIMARY KEY,
        codigo_plan TEXT UNIQUE NOT NULL,
        nombre_plan TEXT NOT NULL,
        segmento TEXT NOT NULL,
        tipo_servicio TEXT NOT NULL,
        cargo_fijo_mensual REAL NOT NULL,
        cuota_datos_gb REAL NOT NULL,
        minutos_voz TEXT NOT NULL,
        tarifa_gb_adicional REAL NOT NULL,
        vigente TEXT NOT NULL
    );

    CREATE TABLE dim_clientes (
        id_cliente INTEGER PRIMARY KEY,
        nombre_completo TEXT NOT NULL,
        tipo_documento TEXT NOT NULL,
        numero_documento TEXT UNIQUE NOT NULL,
        segmento_cliente TEXT NOT NULL,
        region TEXT NOT NULL,
        correo_electronico TEXT,
        telefono_contacto TEXT,
        id_plan_actual INTEGER NOT NULL,
        id_ciclo INTEGER NOT NULL,
        score_crediticio INTEGER NOT NULL,
        fecha_alta TEXT NOT NULL,
        estado_linea TEXT NOT NULL,
        FOREIGN KEY (id_plan_actual) REFERENCES dim_planes(id_plan),
        FOREIGN KEY (id_ciclo) REFERENCES dim_ciclos_facturacion(id_ciclo)
    );

    CREATE TABLE fact_facturas_emitidas (
        id_factura INTEGER PRIMARY KEY,
        numero_recibo TEXT UNIQUE NOT NULL,
        id_cliente INTEGER NOT NULL,
        id_plan INTEGER NOT NULL,
        id_ciclo INTEGER NOT NULL,
        periodo_facturacion TEXT NOT NULL,
        fecha_emision TEXT NOT NULL,
        fecha_vencimiento TEXT NOT NULL,
        monto_cargo_fijo REAL NOT NULL,
        monto_consumo_extra REAL NOT NULL,
        monto_descuentos REAL NOT NULL,
        monto_ajustes REAL NOT NULL,
        subtotal REAL NOT NULL,
        monto_igv REAL NOT NULL,
        monto_total REAL NOT NULL,
        monto_neto_facturado REAL NOT NULL,
        estado_factura TEXT NOT NULL,
        fecha_pago TEXT,
        dias_mora INTEGER NOT NULL,
        es_anomalia_conciliacion INTEGER NOT NULL,
        FOREIGN KEY (id_cliente) REFERENCES dim_clientes(id_cliente),
        FOREIGN KEY (id_plan) REFERENCES dim_planes(id_plan),
        FOREIGN KEY (id_ciclo) REFERENCES dim_ciclos_facturacion(id_ciclo)
    );

    CREATE TABLE fact_ajustes_reclamos (
        id_ajuste INTEGER PRIMARY KEY,
        numero_reclamo TEXT UNIQUE NOT NULL,
        id_factura INTEGER NOT NULL,
        id_cliente INTEGER NOT NULL,
        periodo_facturacion TEXT NOT NULL,
        fecha_registro TEXT NOT NULL,
        tipo_incidencia TEXT NOT NULL,
        monto_reclamado REAL NOT NULL,
        monto_reconocido REAL NOT NULL,
        estado_reclamo TEXT NOT NULL,
        usuario_analista TEXT NOT NULL,
        observaciones TEXT,
        FOREIGN KEY (id_factura) REFERENCES fact_facturas_emitidas(id_factura),
        FOREIGN KEY (id_cliente) REFERENCES dim_clientes(id_cliente)
    );

    CREATE TABLE fact_consumos_cdr (
        id_cdr INTEGER PRIMARY KEY,
        id_cliente INTEGER NOT NULL,
        id_plan INTEGER NOT NULL,
        fecha_hora_evento TEXT NOT NULL,
        tipo_trafico TEXT NOT NULL,
        volumen_mb REAL NOT NULL,
        duracion_segundos INTEGER NOT NULL,
        es_adicional TEXT NOT NULL,
        costo_tasado REAL NOT NULL,
        periodo_facturacion TEXT NOT NULL,
        FOREIGN KEY (id_cliente) REFERENCES dim_clientes(id_cliente),
        FOREIGN KEY (id_plan) REFERENCES dim_planes(id_plan)
    );

    -- Índices de alto rendimiento
    CREATE INDEX idx_facturas_periodo ON fact_facturas_emitidas(periodo_facturacion, id_ciclo);
    CREATE INDEX idx_facturas_cliente ON fact_facturas_emitidas(id_cliente);
    CREATE INDEX idx_facturas_estado ON fact_facturas_emitidas(estado_factura);
    CREATE INDEX idx_cdr_cliente_periodo ON fact_consumos_cdr(id_cliente, periodo_facturacion);
    CREATE INDEX idx_ajustes_tipo ON fact_ajustes_reclamos(tipo_incidencia, estado_reclamo);
    """)

    # 2. Cargar datos desde los CSVs generados
    tablas = [
        ("dim_ciclos_facturacion", "dim_ciclos_facturacion.csv"),
        ("dim_planes", "dim_planes.csv"),
        ("dim_clientes", "dim_clientes.csv"),
        ("fact_facturas_emitidas", "fact_facturas_emitidas.csv"),
        ("fact_ajustes_reclamos", "fact_ajustes_reclamos.csv"),
        ("fact_consumos_cdr", "fact_consumos_cdr.csv"),
    ]

    for tabla, csv_nombre in tablas:
        csv_file = os.path.join(data_dir, csv_nombre)
        if os.path.exists(csv_file):
            df = pd.read_csv(csv_file)
            # Reemplazar NaN en columnas opcionales de texto por None para SQL
            df = df.where(pd.notnull(df), None)
            df.to_sql(tabla, conn, if_exists="append", index=False)
            print(f"[OK] Tabla '{tabla}' cargada exitosamente: {len(df):,} registros.")
        else:
            print(f"[WARN] Archivo no encontrado: {csv_file}")

    conn.commit()
    print("=" * 70)
    print("[SUCCESS] Base de datos creada exitosamente en:", db_path)
    print("=" * 70)

    # 3. Ejecutar y mostrar Consultas Analíticas Avanzadas
    ejecutar_consultas_analiticas(conn)
    conn.close()

def ejecutar_consultas_analiticas(conn):
    print("\n" + "=" * 70)
    print(">> EJECUTANDO CONSULTAS ANALITICAS AVANZADAS (SQLITE / ANSI SQL)")
    print("=" * 70)

    # Consulta 1: Variación Mensual MoM
    q1 = """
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
        printf('S/ %,.2f', facturacion_neta) AS facturacion_neta,
        printf('S/ %,.2f', LAG(facturacion_neta, 1) OVER (ORDER BY periodo_facturacion)) AS fact_mes_anterior,
        ROUND(
            (facturacion_neta - LAG(facturacion_neta, 1) OVER (ORDER BY periodo_facturacion)) 
            / NULLIF(LAG(facturacion_neta, 1) OVER (ORDER BY periodo_facturacion), 0) * 100, 
            2
        ) || ' %' AS variacion_mom_pct,
        ROUND(total_ajustes_nc / NULLIF(facturacion_bruta, 0) * 100, 2) || ' %' AS tasa_ajuste_pct
    FROM metricas_mensuales
    ORDER BY periodo_facturacion DESC;
    """
    df1 = pd.read_sql_query(q1, conn)
    print("\n--- [CASO 1] EVOLUCIÓN MENSUAL Y VARIACIÓN MoM (Month-over-Month) ---")
    print(tabulate(df1, headers="keys", tablefmt="pretty", showindex=False))

    # Consulta 2: Top Motivos de Reclamo y Revenue Leakage
    q2 = """
    SELECT 
        r.tipo_incidencia,
        COUNT(r.id_ajuste) AS total_reclamos,
        printf('S/ %,.2f', SUM(r.monto_reclamado)) AS monto_reclamado,
        printf('S/ %,.2f', SUM(r.monto_reconocido)) AS monto_devuelto,
        ROUND(SUM(r.monto_reconocido) / NULLIF(SUM(r.monto_reclamado), 0) * 100, 2) || ' %' AS efectividad_devolucion_pct,
        DENSE_RANK() OVER (ORDER BY SUM(r.monto_reconocido) DESC) AS rank_impacto
    FROM fact_ajustes_reclamos r
    GROUP BY r.tipo_incidencia
    ORDER BY rank_impacto;
    """
    df2 = pd.read_sql_query(q2, conn)
    print("\n--- [CASO 2] REVENUE LEAKAGE & TOP MOTIVOS DE RECLAMO ---")
    print(tabulate(df2, headers="keys", tablefmt="pretty", showindex=False))

    # Consulta 3: Control Operacional por Ciclos de Corte
    q3 = """
    SELECT 
        c.codigo_ciclo,
        f.periodo_facturacion,
        COUNT(f.id_factura) AS total_recibos,
        printf('S/ %,.2f', SUM(f.monto_total)) AS monto_emitido,
        printf('S/ %,.2f', SUM(CASE WHEN f.estado_factura = 'PAGADA' THEN f.monto_total ELSE 0 END)) AS monto_recaudado,
        printf('S/ %,.2f', SUM(CASE WHEN f.estado_factura = 'VENCIDA' THEN f.monto_total ELSE 0 END)) AS monto_mora,
        ROUND(
            SUM(CASE WHEN f.estado_factura = 'PAGADA' THEN 1.0 ELSE 0.0 END) / COUNT(f.id_factura) * 100, 
            2
        ) || ' %' AS tasa_cobranza_pct,
        ROUND(AVG(f.dias_mora), 1) AS prom_dias_mora
    FROM fact_facturas_emitidas f
    JOIN dim_ciclos_facturacion c ON f.id_ciclo = c.id_ciclo
    GROUP BY c.codigo_ciclo, f.periodo_facturacion
    ORDER BY f.periodo_facturacion DESC, c.codigo_ciclo;
    """
    df3 = pd.read_sql_query(q3, conn)
    print("\n--- [CASO 3] CONTROL OPERACIONAL POR CICLOS (C01, C15, C28) ---")
    print(tabulate(df3.head(6), headers="keys", tablefmt="pretty", showindex=False))

if __name__ == "__main__":
    init_and_load_database()
