import os
import sqlite3
import pandas as pd
import openpyxl
import pytest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

def test_csv_files_exist_and_non_empty():
    required_files = [
        "dim_ciclos_facturacion.csv",
        "dim_planes.csv",
        "dim_clientes.csv",
        "fact_facturas_emitidas.csv",
        "fact_ajustes_reclamos.csv",
        "fact_consumos_cdr.csv"
    ]
    for filename in required_files:
        filepath = os.path.join(DATA_DIR, filename)
        assert os.path.exists(filepath), f"Archivo {filename} no existe en data/"
        df = pd.read_csv(filepath)
        assert len(df) > 0, f"Archivo {filename} esta vacio"

def test_financial_mathematical_integrity():
    df_facturas = pd.read_csv(os.path.join(DATA_DIR, "fact_facturas_emitidas.csv"))
    
    # Validar que subtotal = cargo_fijo + consumo_extra - descuentos
    subtotal_esperado = df_facturas["monto_cargo_fijo"] + df_facturas["monto_consumo_extra"] - df_facturas["monto_descuentos"]
    descuadre_subtotal = (df_facturas["subtotal"] - subtotal_esperado).abs()
    assert (descuadre_subtotal < 0.05).all(), "Existen facturas con calculo de subtotal erroneo"

    # Validar que IGV = 18% del subtotal
    igv_esperado = (df_facturas["subtotal"] * 0.18).round(2)
    descuadre_igv = (df_facturas["monto_igv"] - igv_esperado).abs()
    assert (descuadre_igv < 0.05).all(), "Existen facturas con calculo de IGV erroneo"

    # Validar que Total = Subtotal + IGV
    total_esperado = (df_facturas["subtotal"] + df_facturas["monto_igv"]).round(2)
    descuadre_total = (df_facturas["monto_total"] - total_esperado).abs()
    assert (descuadre_total < 0.05).all(), "Existen facturas con calculo de monto_total erroneo"

    # Validar monto neto facturado
    neto_esperado = (df_facturas["monto_total"] - df_facturas["monto_ajustes"]).round(2)
    descuadre_neto = (df_facturas["monto_neto_facturado"] - neto_esperado).abs()
    assert (descuadre_neto < 0.05).all(), "Existen facturas con calculo de monto_neto_facturado erroneo"

def test_referential_integrity():
    df_facturas = pd.read_csv(os.path.join(DATA_DIR, "fact_facturas_emitidas.csv"))
    df_clientes = pd.read_csv(os.path.join(DATA_DIR, "dim_clientes.csv"))
    df_planes = pd.read_csv(os.path.join(DATA_DIR, "dim_planes.csv"))
    df_ciclos = pd.read_csv(os.path.join(DATA_DIR, "dim_ciclos_facturacion.csv"))
    df_ajustes = pd.read_csv(os.path.join(DATA_DIR, "fact_ajustes_reclamos.csv"))

    clientes_ids = set(df_clientes["id_cliente"])
    planes_ids = set(df_planes["id_plan"])
    ciclos_ids = set(df_ciclos["id_ciclo"])
    facturas_ids = set(df_facturas["id_factura"])

    assert set(df_facturas["id_cliente"]).issubset(clientes_ids), "Hay facturas con id_cliente inexistente"
    assert set(df_facturas["id_plan"]).issubset(planes_ids), "Hay facturas con id_plan inexistente"
    assert set(df_facturas["id_ciclo"]).issubset(ciclos_ids), "Hay facturas con id_ciclo inexistente"
    assert set(df_ajustes["id_factura"]).issubset(facturas_ids), "Hay ajustes con id_factura inexistente"

def test_sqlite_database_tables_and_queries():
    db_path = os.path.join(DATA_DIR, "telecom_analytics.db")
    assert os.path.exists(db_path), "La base de datos telecom_analytics.db no existe"

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    tablas = ["dim_ciclos_facturacion", "dim_planes", "dim_clientes", "fact_facturas_emitidas", "fact_ajustes_reclamos", "fact_consumos_cdr"]
    for t in tablas:
        cursor.execute(f"SELECT COUNT(*) FROM {t};")
        count = cursor.fetchone()[0]
        assert count > 0, f"Tabla {t} esta vacia en SQLite"

    # Probar query con Window Function (LAG)
    cursor.execute("""
        SELECT periodo_facturacion, SUM(monto_total), LAG(SUM(monto_total), 1) OVER (ORDER BY periodo_facturacion)
        FROM fact_facturas_emitidas
        GROUP BY periodo_facturacion;
    """)
    rows = cursor.fetchall()
    assert len(rows) > 0, "Fallo la ejecucion de Window Functions en SQLite"
    conn.close()

def test_excel_report_generated():
    excel_path = os.path.join(DATA_DIR, "Reporte_Operacional_PostFacturacion.xlsx")
    assert os.path.exists(excel_path), "El archivo Excel Reporte_Operacional_PostFacturacion.xlsx no existe"

    wb = openpyxl.load_workbook(excel_path)
    expected_sheets = ["Resumen_Ejecutivo_Ciclos", "Auditoria_Fugas_Ingreso", "Ajustes_Notas_Credito", "Consumos_CDRs_Tasados"]
    for s in expected_sheets:
        assert s in wb.sheetnames, f"La hoja {s} no fue encontrada en el Excel"
