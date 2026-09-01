import os
import sys
import json
import shutil

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

def generate_header_container(v_id, title_text, subtitle_text):
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.1.0/schema.json",
        "name": v_id,
        "position": {
            "x": 30,
            "y": 15,
            "width": 1860,
            "height": 65,
            "z": 1000
        },
        "visual": {
            "visualType": "textbox",
            "objects": {
                "general": [
                    {
                        "properties": {
                            "paragraphs": [
                                {
                                    "textRuns": [
                                        {
                                            "value": f"{title_text}   ",
                                            "textStyle": {
                                                "fontFamily": "Segoe UI Semibold",
                                                "fontSize": "16pt",
                                                "color": "#1B365D"
                                            }
                                        },
                                        {
                                            "value": f"|   {subtitle_text}",
                                            "textStyle": {
                                                "fontFamily": "Segoe UI",
                                                "fontSize": "12pt",
                                                "color": "#5E6C84"
                                            }
                                        }
                                    ]
                                }
                            ]
                        }
                    }
                ]
            }
        }
    }

def generate_visual_container(v_id, v_type, x, y, w, h, projections_by_role):
    query_state = {}
    for role, items in projections_by_role.items():
        projections = []
        for item in items:
            if item["isMeasure"]:
                field_obj = {
                    "Measure": {
                        "Expression": {"SourceRef": {"Entity": item["entity"]}},
                        "Property": item["property"]
                    }
                }
            else:
                field_obj = {
                    "Column": {
                        "Expression": {"SourceRef": {"Entity": item["entity"]}},
                        "Property": item["property"]
                    }
                }
            projections.append({
                "field": field_obj,
                "queryRef": f"{item['entity']}.{item['property']}"
            })
        query_state[role] = {"projections": projections}

    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.1.0/schema.json",
        "name": v_id,
        "position": {
            "x": x,
            "y": y,
            "width": w,
            "height": h,
            "z": 1000
        },
        "visual": {
            "visualType": v_type,
            "query": {
                "queryState": query_state
            }
        }
    }

def build_full_report():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    report_pages_dir = os.path.join(base_dir, "powerbi", "telecom_analytics.Report", "definition", "pages")

    if os.path.exists(report_pages_dir):
        shutil.rmtree(report_pages_dir)
    os.makedirs(report_pages_dir, exist_ok=True)

    # 1. pages.json
    pages_meta = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
        "pageOrder": [
            "page_01_resumen",
            "page_02_auditoria",
            "page_03_cobranzas"
        ],
        "activePageName": "page_01_resumen"
    }
    with open(os.path.join(report_pages_dir, "pages.json"), "w", encoding="utf-8") as f:
        json.dump(pages_meta, f, indent=2, ensure_ascii=False)

    pages = [
        {
            "id": "page_01_resumen",
            "displayName": "📊 Resumen Ejecutivo",
            "header": ("TELECOM BILLING ANALYTICS", "Tablero Ejecutivo & Control de Ciclos de Facturación"),
            "visuals": [
                # 5 KPI Cards
                ("card_fact_total", "card", 30, 90, 350, 130, {"Values": [{"entity": "_Medidas", "property": "Facturación Total", "isMeasure": True}]}),
                ("card_fact_neta", "card", 400, 90, 350, 130, {"Values": [{"entity": "_Medidas", "property": "Facturación Neta", "isMeasure": True}]}),
                ("card_var_mom", "card", 770, 90, 350, 130, {"Values": [{"entity": "_Medidas", "property": "Variación MoM %", "isMeasure": True}]}),
                ("card_suscriptores", "card", 1140, 90, 350, 130, {"Values": [{"entity": "_Medidas", "property": "Total Suscriptores", "isMeasure": True}]}),
                ("card_efectividad", "card", 1510, 90, 380, 130, {"Values": [{"entity": "_Medidas", "property": "Efectividad Cobranza %", "isMeasure": True}]}),
                # Gráfico Temporal
                ("chart_evolucion", "lineChart", 30, 240, 950, 440, {
                    "Category": [{"entity": "dim_calendario", "property": "Periodo", "isMeasure": False}],
                    "Y": [{"entity": "_Medidas", "property": "Facturación Neta", "isMeasure": True}]
                }),
                # Gráfico Donut Ciclos
                ("chart_ciclos", "donutChart", 1000, 240, 430, 440, {
                    "Category": [{"entity": "dim_ciclos_facturacion", "property": "codigo_ciclo", "isMeasure": False}],
                    "Y": [{"entity": "_Medidas", "property": "Facturación Neta", "isMeasure": True}]
                }),
                # Gráfico Barras Segmento
                ("chart_segmentos", "clusteredBarChart", 1450, 240, 440, 440, {
                    "Category": [{"entity": "dim_planes", "property": "segmento", "isMeasure": False}],
                    "Y": [{"entity": "_Medidas", "property": "Total Cargo Fijo", "isMeasure": True}]
                }),
                # Tabla Detallada
                ("tabla_planes", "tableEx", 30, 700, 1860, 350, {
                    "Values": [
                        {"entity": "dim_planes", "property": "nombre_plan", "isMeasure": False},
                        {"entity": "dim_planes", "property": "segmento", "isMeasure": False},
                        {"entity": "dim_planes", "property": "tipo_servicio", "isMeasure": False},
                        {"entity": "_Medidas", "property": "Total Suscriptores", "isMeasure": True},
                        {"entity": "_Medidas", "property": "Total Cargo Fijo", "isMeasure": True},
                        {"entity": "_Medidas", "property": "Facturación Total", "isMeasure": True},
                        {"entity": "_Medidas", "property": "Facturación Neta", "isMeasure": True}
                    ]
                })
            ]
        },
        {
            "id": "page_02_auditoria",
            "displayName": "🛡️ Revenue Assurance",
            "header": ("REVENUE ASSURANCE & AUDITORÍA", "Conciliación Pre-Timbrado, Tasación de Red (CDRs) y Fugas"),
            "visuals": [
                ("card_tasa_error", "card", 30, 90, 440, 130, {"Values": [{"entity": "_Medidas", "property": "Tasa Error Tasación %", "isMeasure": True}]}),
                ("card_total_nc", "card", 490, 90, 440, 130, {"Values": [{"entity": "_Medidas", "property": "Total Notas Crédito", "isMeasure": True}]}),
                ("card_total_cdrs", "card", 950, 90, 440, 130, {"Values": [{"entity": "_Medidas", "property": "Total CDRs Tasados", "isMeasure": True}]}),
                ("card_total_extra", "card", 1410, 90, 480, 130, {"Values": [{"entity": "_Medidas", "property": "Total Consumo Extra", "isMeasure": True}]}),
                ("chart_trafico_cdrs", "clusteredColumnChart", 30, 240, 920, 440, {
                    "Category": [{"entity": "fact_consumos_cdr", "property": "tipo_trafico", "isMeasure": False}],
                    "Y": [{"entity": "fact_consumos_cdr", "property": "costo_tasado", "isMeasure": False}]
                }),
                ("chart_incidencias", "donutChart", 970, 240, 920, 440, {
                    "Category": [{"entity": "fact_ajustes_reclamos", "property": "tipo_incidencia", "isMeasure": False}],
                    "Y": [{"entity": "fact_ajustes_reclamos", "property": "monto_reconocido", "isMeasure": False}]
                }),
                ("tabla_ajustes", "tableEx", 30, 700, 1860, 350, {
                    "Values": [
                        {"entity": "fact_ajustes_reclamos", "property": "numero_reclamo", "isMeasure": False},
                        {"entity": "fact_ajustes_reclamos", "property": "periodo_facturacion", "isMeasure": False},
                        {"entity": "fact_ajustes_reclamos", "property": "tipo_incidencia", "isMeasure": False},
                        {"entity": "fact_ajustes_reclamos", "property": "monto_reclamado", "isMeasure": False},
                        {"entity": "fact_ajustes_reclamos", "property": "monto_reconocido", "isMeasure": False},
                        {"entity": "fact_ajustes_reclamos", "property": "estado_reclamo", "isMeasure": False}
                    ]
                })
            ]
        },
        {
            "id": "page_03_cobranzas",
            "displayName": "💳 Cartera & Cobranzas",
            "header": ("GESTIÓN DE COBRANZAS & MOROSIDAD", "Recaudación Efectiva, Días de Mora (DSO) y Exposición al Riesgo"),
            "visuals": [
                ("card_monto_recaudado", "card", 30, 90, 580, 130, {"Values": [{"entity": "_Medidas", "property": "Monto Recaudado", "isMeasure": True}]}),
                ("card_cartera_mora", "card", 640, 90, 580, 130, {"Values": [{"entity": "_Medidas", "property": "Cartera en Mora", "isMeasure": True}]}),
                ("card_dias_mora", "card", 1250, 90, 640, 130, {"Values": [{"entity": "_Medidas", "property": "Promedio Días Mora", "isMeasure": True}]}),
                ("chart_mora_region", "clusteredBarChart", 30, 240, 920, 440, {
                    "Category": [{"entity": "dim_clientes", "property": "region", "isMeasure": False}],
                    "Y": [{"entity": "_Medidas", "property": "Cartera en Mora", "isMeasure": True}]
                }),
                ("chart_estado_facturas", "donutChart", 970, 240, 920, 440, {
                    "Category": [{"entity": "fact_facturas_emitidas", "property": "estado_factura", "isMeasure": False}],
                    "Y": [{"entity": "_Medidas", "property": "Facturación Total", "isMeasure": True}]
                }),
                ("tabla_mora_cliente", "tableEx", 30, 700, 1860, 350, {
                    "Values": [
                        {"entity": "dim_clientes", "property": "region", "isMeasure": False},
                        {"entity": "dim_clientes", "property": "estado_linea", "isMeasure": False},
                        {"entity": "_Medidas", "property": "Total Suscriptores", "isMeasure": True},
                        {"entity": "_Medidas", "property": "Facturación Total", "isMeasure": True},
                        {"entity": "_Medidas", "property": "Monto Recaudado", "isMeasure": True},
                        {"entity": "_Medidas", "property": "Cartera en Mora", "isMeasure": True},
                        {"entity": "_Medidas", "property": "Efectividad Cobranza %", "isMeasure": True}
                    ]
                })
            ]
        }
    ]

    for p in pages:
        p_folder = os.path.join(report_pages_dir, p["id"])
        visuals_dir = os.path.join(p_folder, "visuals")
        os.makedirs(visuals_dir, exist_ok=True)

        page_json = {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
            "name": p["id"],
            "displayName": p["displayName"],
            "displayOption": "FitToPage",
            "height": 1080,
            "width": 1920
        }
        with open(os.path.join(p_folder, "page.json"), "w", encoding="utf-8") as f:
            json.dump(page_json, f, indent=2, ensure_ascii=False)

        # 1. Crear Header Banner
        header_title, header_subtitle = p["header"]
        header_container = generate_header_container("banner_header", header_title, header_subtitle)
        header_folder = os.path.join(visuals_dir, "banner_header")
        os.makedirs(header_folder, exist_ok=True)
        with open(os.path.join(header_folder, "visual.json"), "w", encoding="utf-8") as f:
            json.dump(header_container, f, indent=2, ensure_ascii=False)

        # 2. Crear visuales
        for v_id, v_type, x, y, w, h, projections in p["visuals"]:
            v_folder = os.path.join(visuals_dir, v_id)
            os.makedirs(v_folder, exist_ok=True)
            v_json = generate_visual_container(v_id, v_type, x, y, w, h, projections)
            with open(os.path.join(v_folder, "visual.json"), "w", encoding="utf-8") as f:
                json.dump(v_json, f, indent=2, ensure_ascii=False)

    print("[SUCCESS] Reporte PBIR generado con Headers y 24 visualizaciones en 3 páginas.")

if __name__ == "__main__":
    build_full_report()
