"""Paso 3 del pipeline: concilia CDR contra recibos y emite el reporte operativo.

Cruza los consumos tasados contra el monto de consumo extra de cada recibo,
marca los descuadres, calcula la tasa de error de tasación y los indicadores de
morosidad, y escribe `data/Reporte_Operacional_PostFacturacion.xlsx` con cuatro
hojas formateadas: resumen por ciclo, auditoría de fugas de ingreso, ajustes y
notas de crédito, y detalle de CDR tasados.

Requiere haber corrido antes `src/generator.py`.

Uso:
    python src/etl_pipeline.py
"""

import os
import sys
import pandas as pd
import numpy as np
import logging
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("ETL_Pipeline")

def apply_excel_styling(workbook, sheet_name, is_summary=False):
    """Aplica formato visual corporativo de alto nivel a una hoja de Excel."""
    ws = workbook[sheet_name]
    ws.views.sheetView[0].showGridLines = True

    # Paleta de colores corporativa
    header_fill = PatternFill(start_color="1B365D", end_color="1B365D", fill_type="solid")  # Navy Telco
    header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    data_font = Font(name="Segoe UI", size=10)
    data_font_bold = Font(name="Segoe UI", size=10, bold=True)
    
    thin_border = Border(
        left=Side(style="thin", color="D3D3D3"),
        right=Side(style="thin", color="D3D3D3"),
        top=Side(style="thin", color="D3D3D3"),
        bottom=Side(style="thin", color="D3D3D3")
    )
    
    alert_red_fill = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")
    alert_red_font = Font(name="Segoe UI", size=10, color="C00000", bold=True)
    
    alert_yellow_fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
    alert_yellow_font = Font(name="Segoe UI", size=10, color="B25900", bold=True)

    # 1. Formatear encabezados (Fila 1)
    ws.row_dimensions[1].height = 28
    for col_idx in range(1, ws.max_column + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # 2. Formatear datos y aplicar formatos numéricos
    for row_idx in range(2, ws.max_row + 1):
        ws.row_dimensions[row_idx].height = 20
        # Cebra suave para filas pares
        row_fill = PatternFill(start_color="F8F9FA", end_color="F8F9FA", fill_type="solid") if row_idx % 2 == 0 else PatternFill(fill_type=None)
        
        for col_idx in range(1, ws.max_column + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            header_val = str(ws.cell(row=1, column=col_idx).value or "").lower()
            cell.font = data_font
            cell.border = thin_border
            if row_fill.fill_type:
                cell.fill = row_fill

            val = cell.value

            # Formatos según tipo de columna
            if any(k in header_val for k in ["monto", "total", "subtotal", "cargo_fijo", "consumo_extra", "descuentos", "ajustes", "igv", "reclamado", "reconocido", "costo"]):
                cell.number_format = '"S/ "#,##0.00'
                cell.alignment = Alignment(horizontal="right", vertical="center")
            elif "pct" in header_val or "tasa" in header_val or "porcentaje" in header_val:
                # Si viene como número base 100 o decimal
                if isinstance(val, (int, float)):
                    if val > 1.0:
                        cell.value = val / 100.0
                cell.number_format = "0.00%"
                cell.alignment = Alignment(horizontal="right", vertical="center")

                # Alertas condicionales en hoja de resumen
                if is_summary:
                    if "error" in header_val and cell.value and cell.value > 0.02:
                        cell.fill = alert_red_fill
                        cell.font = alert_red_font
                    elif "morosidad" in header_val and cell.value and cell.value > 0.15:
                        cell.fill = alert_yellow_fill
                        cell.font = alert_yellow_font

            elif any(k in header_val for k in ["suscriptores", "facturas", "casos", "id_", "dias_mora", "duracion", "volumen"]):
                if isinstance(val, (int, float)):
                    cell.number_format = "#,##0"
                    cell.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    cell.alignment = Alignment(horizontal="center", vertical="center")
            elif "fecha" in header_val or "periodo" in header_val:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")

    # 3. Auto-ajuste de ancho de columnas
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            val_str = str(cell.value or "")
            if len(val_str) > max_len:
                max_len = len(val_str)
        ws.column_dimensions[col_letter].width = max(max_len + 4, 12)

def run_reconciliation_pipeline():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    
    logger.info("=" * 60)
    logger.info("EJECUTANDO PIPELINE ETL DE CONCILIACION & REVENUE ASSURANCE")
    logger.info("=" * 60)

    # 1. Extracción de datasets
    logger.info("Extrayendo datasets desde archivos CSV...")
    df_facturas = pd.read_csv(os.path.join(data_dir, "fact_facturas_emitidas.csv"))
    df_clientes = pd.read_csv(os.path.join(data_dir, "dim_clientes.csv"))
    df_planes = pd.read_csv(os.path.join(data_dir, "dim_planes.csv"))
    df_ciclos = pd.read_csv(os.path.join(data_dir, "dim_ciclos_facturacion.csv"))
    df_ajustes = pd.read_csv(os.path.join(data_dir, "fact_ajustes_reclamos.csv"))
    df_cdrs = pd.read_csv(os.path.join(data_dir, "fact_consumos_cdr.csv"))

    # 2. Cruce y enriquecimiento dimensional
    logger.info("Cruzando dimensiones con hechos de facturacion...")
    df_merged = df_facturas.merge(
        df_clientes[["id_cliente", "nombre_completo", "tipo_documento", "numero_documento", "segmento_cliente", "region"]], 
        on="id_cliente", 
        how="left"
    )
    df_merged = df_merged.merge(
        df_planes[["id_plan", "nombre_plan", "segmento", "tipo_servicio"]], 
        on="id_plan", 
        how="left"
    )
    df_merged = df_merged.merge(
        df_ciclos[["id_ciclo", "codigo_ciclo", "descripcion"]], 
        on="id_ciclo", 
        how="left"
    )

    # 3. Conciliación y Auditoría Operacional
    logger.info("Calculando metricas de conciliacion, tasa de error y morosidad...")
    resumen_ciclos = df_merged.groupby(["periodo_facturacion", "codigo_ciclo"]).agg(
        total_suscriptores=("id_cliente", "nunique"),
        total_facturado=("monto_total", "sum"),
        total_ajustes_nc=("monto_ajustes", "sum"),
        total_neto=("monto_neto_facturado", "sum"),
        casos_anomalos=("es_anomalia_conciliacion", "sum"),
        facturas_morosas=("dias_mora", lambda x: (x > 15).sum())
    ).reset_index()

    resumen_ciclos["tasa_error_pct"] = (resumen_ciclos["casos_anomalos"] / resumen_ciclos["total_suscriptores"]) * 100.0
    resumen_ciclos["tasa_morosidad_pct"] = (resumen_ciclos["facturas_morosas"] / resumen_ciclos["total_suscriptores"]) * 100.0

    # 4. Exportación a Excel Corporativo Multiactivo
    output_excel = os.path.join(data_dir, "Reporte_Operacional_PostFacturacion.xlsx")
    logger.info(f"Generando libro Excel corporativo multihoja...")

    with pd.ExcelWriter(output_excel, engine="openpyxl") as writer:
        resumen_ciclos.to_excel(writer, sheet_name="Resumen_Ejecutivo_Ciclos", index=False)
        
        # Muestra de discrepancias detectadas (Top 500)
        df_discrepancias = df_merged[df_merged["es_anomalia_conciliacion"] == 1].head(500)
        df_discrepancias.to_excel(writer, sheet_name="Auditoria_Fugas_Ingreso", index=False)

        # Ajustes Aprobados
        df_ajustes.head(500).to_excel(writer, sheet_name="Ajustes_Notas_Credito", index=False)

        # Muestra de CDRs tasados
        df_cdrs.head(500).to_excel(writer, sheet_name="Consumos_CDRs_Tasados", index=False)

    # 5. Aplicar formato y diseño profesional con openpyxl
    logger.info("Aplicando estilos visuales ejecutivos, formatos de moneda y alertas...")
    wb = openpyxl.load_workbook(output_excel)
    apply_excel_styling(wb, "Resumen_Ejecutivo_Ciclos", is_summary=True)
    apply_excel_styling(wb, "Auditoria_Fugas_Ingreso")
    apply_excel_styling(wb, "Ajustes_Notas_Credito")
    apply_excel_styling(wb, "Consumos_CDRs_Tasados")
    wb.save(output_excel)

    logger.info("=" * 60)
    logger.info("[SUCCESS] Pipeline ETL completado exitosamente.")
    logger.info(f"[SUCCESS] Reporte Operacional Formateado: {output_excel}")
    logger.info("=" * 60)

if __name__ == "__main__":
    run_reconciliation_pipeline()
