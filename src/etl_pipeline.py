import os
import pandas as pd
import numpy as np
from datetime import datetime

def run_reconciliation_pipeline():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    
    print("=" * 60)
    print("⚡ EJECUTANDO PIPELINE ETL DE CONCILIACIÓN & REVENUE ASSURANCE")
    print("=" * 60)

    # 1. Extracción de datasets
    df_facturas = pd.read_csv(os.path.join(data_dir, "fact_facturas_emitidas.csv"))
    df_clientes = pd.read_csv(os.path.join(data_dir, "dim_clientes.csv"))
    df_planes = pd.read_csv(os.path.join(data_dir, "dim_planes.csv"))
    df_ciclos = pd.read_csv(os.path.join(data_dir, "dim_ciclos_facturacion.csv"))
    df_ajustes = pd.read_csv(os.path.join(data_dir, "fact_ajustes_reclamos.csv"))

    # 2. Cruce y enriquecimiento dimensional
    df_merged = df_facturas.merge(df_clientes[["id_cliente", "nombre_completo", "tipo_documento", "numero_documento", "departamento"]], on="id_cliente", how="left")
    df_merged = df_merged.merge(df_planes[["id_plan", "nombre_plan", "segmento", "tipo_servicio"]], on="id_plan", how="left")
    df_merged = df_merged.merge(df_ciclos[["id_ciclo", "codigo_ciclo", "descripcion"]], on="id_ciclo", how="left")

    # 3. Conciliación y Auditoría Operacional
    print("🔍 Auditando discrepancias de ciclos y consumos anómalos...")
    resumen_ciclos = df_merged.groupby(["periodo_facturacion", "codigo_ciclo"]).agg(
        total_suscriptores=("id_cliente", "nunique"),
        total_facturado=("monto_total", "sum"),
        total_ajustes_nc=("monto_ajustes", "sum"),
        total_neto=("monto_neto_facturado", "sum"),
        casos_anomalos=("es_anomalia_conciliacion", "sum"),
        facturas_morosas=("dias_mora", lambda x: (x > 15).sum())
    ).reset_index()

    resumen_ciclos["tasa_error_pct"] = round((resumen_ciclos["casos_anomalos"] / resumen_ciclos["total_suscriptores"]) * 100, 2)
    resumen_ciclos["tasa_morosidad_pct"] = round((resumen_ciclos["facturas_morosas"] / resumen_ciclos["total_suscriptores"]) * 100, 2)

    # 4. Exportación a Excel Corporativo Multiactivo
    output_excel = os.path.join(data_dir, "Reporte_Operacional_PostFacturacion.xlsx")
    with pd.ExcelWriter(output_excel, engine="openpyxl") as writer:
        resumen_ciclos.to_excel(writer, sheet_name="Resumen_Ejecutivo_Ciclos", index=False)
        
        # Muestra de discrepancias detectadas (Top 500)
        df_discrepancias = df_merged[df_merged["es_anomalia_conciliacion"] == 1].head(500)
        df_discrepancias.to_excel(writer, sheet_name="Auditoria_Fugas_Ingreso", index=False)

        # Ajustes Aprobados
        df_ajustes.head(500).to_excel(writer, sheet_name="Ajustes_Notas_Credito", index=False)

    print(f"✔ Pipeline ETL completado exitosamente.")
    print(f"📊 Reporte Operacional Corporativo generado en: {output_excel}")
    print("=" * 60)

if __name__ == "__main__":
    run_reconciliation_pipeline()
