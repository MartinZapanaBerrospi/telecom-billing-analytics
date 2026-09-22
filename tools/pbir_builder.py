"""Andamiaje del informe PBIR. NO forma parte del pipeline: no lo ejecutes a ciegas.

Este script generó desde cero los JSON de `powerbi/telecom_analytics.Report/`
(las tres páginas, sus visuales, el posicionamiento del lienzo y el estilo de
los contenedores) cuando se armó el informe. Se conserva porque documenta cómo
se construyó el tablero de forma programática en lugar de a mano.

Advertencia: el informe versionado ya divergió de lo que produce este archivo,
porque Power BI Desktop lo reescribió al guardarlo y algunos visuales se
ajustaron después. **Ejecutarlo borra la carpeta `pages/` y la regenera**,
perdiendo esos ajustes. Úsalo solo si quieres volver a partir del diseño base,
y revisa el `git diff` antes de aceptar el resultado.

Para cambios puntuales del tablero, edita el informe en Power BI Desktop o
modifica el `visual.json` correspondiente.
"""

import os
import sys
import json
import shutil

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

def get_container_styling():
    return {
        "background": [
            {
                "properties": {
                    "show": {"expr": {"Literal": {"Value": "true"}}},
                    "color": {"solid": {"color": "#FFFFFF"}},
                    "transparency": {"expr": {"Literal": {"Value": "0D"}}}
                }
            }
        ],
        "border": [
            {
                "properties": {
                    "show": {"expr": {"Literal": {"Value": "true"}}},
                    "color": {"solid": {"color": "#E2E8F0"}},
                    "radius": {"expr": {"Literal": {"Value": "12D"}}}
                }
            }
        ],
        "dropShadow": [
            {
                "properties": {
                    "show": {"expr": {"Literal": {"Value": "true"}}},
                    "color": {"solid": {"color": "#94A3B8"}},
                    "position": {"expr": {"Literal": {"Value": "'Outer'"}}},
                    "preset": {"expr": {"Literal": {"Value": "'BottomRight'"}}}
                }
            }
        ]
    }

def generate_header_container(v_id, title_text, subtitle_text, page_badge):
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.1.0/schema.json",
        "name": v_id,
        "position": {
            "x": 25,
            "y": 15,
            "width": 1870,
            "height": 75,
            "z": 1000
        },
        "visual": {
            "visualType": "textbox",
            "visualContainerObjects": {
                "background": [
                    {
                        "properties": {
                            "show": {"expr": {"Literal": {"Value": "true"}}},
                            "color": {"solid": {"color": "#1B365D"}},
                            "transparency": {"expr": {"Literal": {"Value": "0D"}}}
                        }
                    }
                ],
                "border": [
                    {
                        "properties": {
                            "show": {"expr": {"Literal": {"Value": "true"}}},
                            "color": {"solid": {"color": "#0F233D"}},
                            "radius": {"expr": {"Literal": {"Value": "10D"}}}
                        }
                    }
                ],
                "dropShadow": [
                    {
                        "properties": {
                            "show": {"expr": {"Literal": {"Value": "true"}}},
                            "color": {"solid": {"color": "#64748B"}},
                            "position": {"expr": {"Literal": {"Value": "'Outer'"}}},
                            "preset": {"expr": {"Literal": {"Value": "'BottomRight'"}}}
                        }
                    }
                ]
            },
            "objects": {
                "general": [
                    {
                        "properties": {
                            "paragraphs": [
                                {
                                    "horizontalTextAlignment": "left",
                                    "textRuns": [
                                        {
                                            "value": f"  📡  {title_text}   ",
                                            "textStyle": {
                                                "fontFamily": "Segoe UI",
                                                "fontSize": "22pt",
                                                "color": "#FFFFFF",
                                                "fontWeight": "bold"
                                            }
                                        },
                                        {
                                            "value": f" |   {subtitle_text}                                                                                                    ",
                                            "textStyle": {
                                                "fontFamily": "Segoe UI",
                                                "fontSize": "13pt",
                                                "color": "#93C5FD"
                                            }
                                        },
                                        {
                                            "value": f"[{page_badge}]",
                                            "textStyle": {
                                                "fontFamily": "Segoe UI Semibold",
                                                "fontSize": "11pt",
                                                "color": "#38BDF8",
                                                "fontWeight": "bold"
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
            "visualContainerObjects": get_container_styling(),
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
            "header": ("TELECOM BILLING ANALYTICS", "Tablero Ejecutivo & Control de Ciclos de Facturación", "C-LEVEL OVERVIEW"),
            "visuals": [
                # 5 KPI Cards Superiores
                ("card_fact_total", "card", 25, 100, 355, 125, {"Values": [{"entity": "_Medidas", "property": "Facturación Total", "isMeasure": True}]}),
                ("card_fact_neta", "card", 395, 100, 355, 125, {"Values": [{"entity": "_Medidas", "property": "Facturación Neta", "isMeasure": True}]}),
                ("card_var_mom", "card", 765, 100, 355, 125, {"Values": [{"entity": "_Medidas", "property": "Variación MoM %", "isMeasure": True}]}),
                ("card_suscriptores", "card", 1135, 100, 355, 125, {"Values": [{"entity": "_Medidas", "property": "Total Suscriptores", "isMeasure": True}]}),
                ("card_efectividad", "card", 1505, 100, 390, 125, {"Values": [{"entity": "_Medidas", "property": "Efectividad Cobranza %", "isMeasure": True}]}),
                # Gráfico de Evolución Temporal
                ("chart_evolucion", "lineChart", 25, 235, 930, 445, {
                    "Category": [{"entity": "dim_calendario", "property": "Periodo", "isMeasure": False}],
                    "Y": [{"entity": "_Medidas", "property": "Facturación Neta", "isMeasure": True}]
                }),
                # Gráfico Donut de Ciclos de Corte
                ("chart_ciclos", "donutChart", 975, 235, 440, 445, {
                    "Category": [{"entity": "dim_ciclos_facturacion", "property": "codigo_ciclo", "isMeasure": False}],
                    "Y": [{"entity": "_Medidas", "property": "Facturación Neta", "isMeasure": True}]
                }),
                # Gráfico Barras por Segmento
                ("chart_segmentos", "clusteredBarChart", 1435, 235, 460, 445, {
                    "Category": [{"entity": "dim_planes", "property": "segmento", "isMeasure": False}],
                    "Y": [{"entity": "_Medidas", "property": "Total Cargo Fijo", "isMeasure": True}]
                }),
                # Tabla Detallada por Plan Tarifario
                ("tabla_planes", "tableEx", 25, 690, 1870, 360, {
                    "Values": [
                        {"entity": "dim_planes", "property": "nombre_plan", "isMeasure": False},
                        {"entity": "dim_planes", "property": "segmento", "isMeasure": False},
                        {"entity": "dim_planes", "property": "tipo_servicio", "isMeasure": False},
                        {"entity": "_Medidas", "property": "Total Suscriptores", "isMeasure": True},
                        {"entity": "_Medidas", "property": "Total Cargo Fijo", "isMeasure": True},
                        {"entity": "_Medidas", "property": "Total Consumo Extra", "isMeasure": True},
                        {"entity": "_Medidas", "property": "Facturación Total", "isMeasure": True},
                        {"entity": "_Medidas", "property": "Facturación Neta", "isMeasure": True}
                    ]
                })
            ]
        },
        {
            "id": "page_02_auditoria",
            "displayName": "🛡️ Revenue Assurance",
            "header": ("REVENUE ASSURANCE & AUDITORÍA", "Conciliación Pre-Timbrado, Tasación de Red (CDRs) y Fugas de Ingreso", "AUDIT & FRAUD CONTROL"),
            "visuals": [
                # 4 KPI Cards Superiores
                ("card_tasa_error", "card", 25, 100, 445, 125, {"Values": [{"entity": "_Medidas", "property": "Tasa Error Tasación %", "isMeasure": True}]}),
                ("card_total_nc", "card", 485, 100, 445, 125, {"Values": [{"entity": "_Medidas", "property": "Total Notas Crédito", "isMeasure": True}]}),
                ("card_total_cdrs", "card", 945, 100, 445, 125, {"Values": [{"entity": "_Medidas", "property": "Total CDRs Tasados", "isMeasure": True}]}),
                ("card_total_extra", "card", 1405, 100, 490, 125, {"Values": [{"entity": "_Medidas", "property": "Total Consumo Extra", "isMeasure": True}]}),
                # Gráfico Columnas: Tráfico tasado con medida SUM
                ("chart_trafico_cdrs", "clusteredColumnChart", 25, 235, 915, 445, {
                    "Category": [{"entity": "fact_consumos_cdr", "property": "tipo_trafico", "isMeasure": False}],
                    "Y": [{"entity": "_Medidas", "property": "Total Costo Tasado CDR", "isMeasure": True}]
                }),
                # Gráfico Donut: Reclamos agrupados con medida SUM
                ("chart_incidencias", "donutChart", 960, 235, 935, 445, {
                    "Category": [{"entity": "fact_ajustes_reclamos", "property": "tipo_incidencia", "isMeasure": False}],
                    "Y": [{"entity": "_Medidas", "property": "Total Monto Ajustado NC", "isMeasure": True}]
                }),
                # Tabla Detallada de Auditoría y Reclamos
                ("tabla_ajustes", "tableEx", 25, 690, 1870, 360, {
                    "Values": [
                        {"entity": "fact_ajustes_reclamos", "property": "numero_reclamo", "isMeasure": False},
                        {"entity": "fact_ajustes_reclamos", "property": "periodo_facturacion", "isMeasure": False},
                        {"entity": "fact_ajustes_reclamos", "property": "tipo_incidencia", "isMeasure": False},
                        {"entity": "fact_ajustes_reclamos", "property": "monto_reclamado", "isMeasure": False},
                        {"entity": "fact_ajustes_reclamos", "property": "monto_reconocido", "isMeasure": False},
                        {"entity": "fact_ajustes_reclamos", "property": "estado_reclamo", "isMeasure": False},
                        {"entity": "fact_ajustes_reclamos", "property": "usuario_analista", "isMeasure": False}
                    ]
                })
            ]
        },
        {
            "id": "page_03_cobranzas",
            "displayName": "💳 Cartera & Cobranzas",
            "header": ("GESTIÓN DE COBRANZAS & MOROSIDAD", "Recaudación Efectiva, Días de Mora (DSO) y Exposición al Riesgo", "CREDIT & COLLECTIONS"),
            "visuals": [
                # 3 KPI Cards Superiores
                ("card_monto_recaudado", "card", 25, 100, 595, 125, {"Values": [{"entity": "_Medidas", "property": "Monto Recaudado", "isMeasure": True}]}),
                ("card_cartera_mora", "card", 640, 100, 595, 125, {"Values": [{"entity": "_Medidas", "property": "Cartera en Mora", "isMeasure": True}]}),
                ("card_dias_mora", "card", 1255, 100, 640, 125, {"Values": [{"entity": "_Medidas", "property": "Promedio Días Mora", "isMeasure": True}]}),
                # Gráfico Barras: Morosidad por Región
                ("chart_mora_region", "clusteredBarChart", 25, 235, 915, 445, {
                    "Category": [{"entity": "dim_clientes", "property": "region", "isMeasure": False}],
                    "Y": [{"entity": "_Medidas", "property": "Cartera en Mora", "isMeasure": True}]
                }),
                # Gráfico Donut: Estado de Facturación
                ("chart_estado_facturas", "donutChart", 960, 235, 935, 445, {
                    "Category": [{"entity": "fact_facturas_emitidas", "property": "estado_factura", "isMeasure": False}],
                    "Y": [{"entity": "_Medidas", "property": "Facturación Total", "isMeasure": True}]
                }),
                # Tabla de Riesgo por Segmento de Suscriptores
                ("tabla_mora_cliente", "tableEx", 25, 690, 1870, 360, {
                    "Values": [
                        {"entity": "dim_clientes", "property": "region", "isMeasure": False},
                        {"entity": "dim_clientes", "property": "segmento_cliente", "isMeasure": False},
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

        # Fondo del lienzo
        page_json = {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
            "name": p["id"],
            "displayName": p["displayName"],
            "displayOption": "FitToPage",
            "height": 1080,
            "width": 1920,
            "objects": {
                "background": [
                    {
                        "properties": {
                            "color": {
                                "solid": {
                                    "color": "#F0F2F6"
                                }
                            },
                            "transparency": {
                                "expr": {
                                    "Literal": {
                                        "Value": "0D"
                                    }
                                }
                            }
                        }
                    }
                ]
            }
        }
        with open(os.path.join(p_folder, "page.json"), "w", encoding="utf-8") as f:
            json.dump(page_json, f, indent=2, ensure_ascii=False)

        # 1. Header Banner
        title, sub, badge = p["header"]
        header_container = generate_header_container("banner_header", title, sub, badge)
        header_folder = os.path.join(visuals_dir, "banner_header")
        os.makedirs(header_folder, exist_ok=True)
        with open(os.path.join(header_folder, "visual.json"), "w", encoding="utf-8") as f:
            json.dump(header_container, f, indent=2, ensure_ascii=False)

        # 2. Visuales
        for v_id, v_type, x, y, w, h, projections in p["visuals"]:
            v_folder = os.path.join(visuals_dir, v_id)
            os.makedirs(v_folder, exist_ok=True)
            v_json = generate_visual_container(v_id, v_type, x, y, w, h, projections)
            with open(os.path.join(v_folder, "visual.json"), "w", encoding="utf-8") as f:
                json.dump(v_json, f, indent=2, ensure_ascii=False)

    print("[SUCCESS] Reporte PBIR actualizado con diseño Vantage Assurance de Stitch.")

if __name__ == "__main__":
    build_full_report()
