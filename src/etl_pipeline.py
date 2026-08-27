# -*- coding: utf-8 -*-
"""
Pipeline ETL & Reporte Operacional Automatizado de Post Facturación
Autor: Martín Zapana Berrospi
"""
import pandas as pd
import numpy as np
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

def ejecutar_pipeline():
    print("[*] Iniciando Pipeline de Auditoria y Conciliacion de Facturacion...")

    # 1. Cargar datos
    df_clientes = pd.read_csv(DATA_DIR / "dim_clientes.csv")
    df_planes = pd.read_csv(DATA_DIR / "dim_planes.csv")
    df_ciclos = pd.read_csv(DATA_DIR / "dim_ciclos_facturacion.csv")
    df_facturas = pd.read_csv(DATA_DIR / "fact_facturas_emitidas.csv")
    df_ajustes = pd.read_csv(DATA_DIR / "fact_ajustes_reclamos.csv")

    # 2. Cruce de datos (Data Enrichment)
    df_merged = df_facturas.merge(df_clientes, on="id_cliente", how="left")
    df_merged = df_merged.merge(df_planes, on="id_plan", how="left")
    df_merged = df_merged.merge(df_ciclos, on="id_ciclo", how="left")

    # 3. Resumen Ejecutivo por Periodo
    resumen_periodo = df_merged.groupby("periodo_facturacion").agg(
        total_facturas=("id_factura", "count"),
        monto_facturado=("monto_total", "sum"),
        monto_cargo_fijo=("monto_cargo_fijo", "sum"),
        monto_adicionales=("monto_consumo_extra", "sum"),
        monto_ajustes_nc=("monto_ajustes", "sum"),
        monto_recaudado=("monto_total", lambda x: x[df_merged.loc[x.index, "estado_factura"] == "PAGADA"].sum()),
        facturas_morosas=("id_factura", lambda x: (df_merged.loc[x.index, "estado_factura"] == "VENCIDA").sum()),
    ).reset_index()

    resumen_periodo["tasa_cobranza_pct"] = round((resumen_periodo["monto_recaudado"] / resumen_periodo["monto_facturado"]) * 100, 2)
    resumen_periodo["tasa_error_ajustes_pct"] = round((resumen_periodo["monto_ajustes_nc"] / resumen_periodo["monto_facturado"]) * 100, 2)

    # 4. Auditoría de Ciclos Operativos
    auditoria_ciclos = df_merged.groupby(["periodo_facturacion", "codigo_ciclo", "descripcion"]).agg(
        volumen_recibos=("id_factura", "count"),
        facturacion_total=("monto_total", "sum"),
        adicionales_promedio=("monto_consumo_extra", "mean"),
        reclamos_generados=("id_factura", lambda x: (df_merged.loc[x.index, "estado_factura"] == "EN_RECLAMO").sum())
    ).reset_index()

    # 5. Análisis de Incidencias y Revenue Leakage
    resumen_incidencias = df_ajustes.groupby("tipo_incidencia").agg(
        total_casos=("id_ajuste", "count"),
        monto_reclamado=("monto_reclamado", "sum"),
        monto_reconocido=("monto_reconocido", "sum"),
        casos_procedentes=("estado_reclamo", lambda x: (x == "PROCEDE").sum())
    ).reset_index()
    resumen_incidencias["efectividad_pct"] = round((resumen_incidencias["casos_procedentes"] / resumen_incidencias["total_casos"]) * 100, 2)

    # 6. Generación de Reporte en Excel Multitesta Automatizado
    excel_path = DATA_DIR / "Reporte_Operacional_PostFacturacion.xlsx"
    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        resumen_periodo.to_excel(writer, sheet_name="Resumen_Ejecutivo", index=False)
        auditoria_ciclos.to_excel(writer, sheet_name="Auditoria_Ciclos", index=False)
        resumen_incidencias.to_excel(writer, sheet_name="Analisis_Reclamos", index=False)
        df_merged[df_merged["estado_factura"] == "EN_RECLAMO"].head(500).to_excel(writer, sheet_name="Casos_En_Disputa", index=False)

    print(f"[OK] Reporte operacional exportado a: {excel_path}")

if __name__ == "__main__":
    ejecutar_pipeline()
