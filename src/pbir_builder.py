import os
import sys
import json
import shutil

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

def build_pbir_report():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    report_dir = os.path.join(base_dir, "powerbi", "telecom_analytics.Report", "definition")
    pages_dir = os.path.join(report_dir, "pages")

    # Limpiar páginas previas
    if os.path.exists(pages_dir):
        shutil.rmtree(pages_dir)
    os.makedirs(pages_dir, exist_ok=True)

    # 1. Crear pages.json
    pages_metadata = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
        "pageOrder": [
            "page_01_resumen",
            "page_02_auditoria",
            "page_03_cobranzas"
        ],
        "activePageName": "page_01_resumen"
    }
    with open(os.path.join(pages_dir, "pages.json"), "w", encoding="utf-8") as f:
        json.dump(pages_metadata, f, indent=2, ensure_ascii=False)

    # Definir las 3 páginas
    pages_config = [
        {
            "id": "page_01_resumen",
            "displayName": "📊 Resumen Ejecutivo",
            "visuals": [
                # Card 1: Facturación Total
                {
                    "id": "card_fact_total",
                    "x": 30, "y": 40, "w": 350, "h": 140,
                    "type": "card",
                    "projections": {"Values": [{"entity": "_Medidas", "property": "Facturación Total", "isMeasure": True}]}
                },
                # Card 2: Facturación Neta
                {
                    "id": "card_fact_neta",
                    "x": 400, "y": 40, "w": 350, "h": 140,
                    "type": "card",
                    "projections": {"Values": [{"entity": "_Medidas", "property": "Facturación Neta", "isMeasure": True}]}
                },
                # Card 3: Variación MoM %
                {
                    "id": "card_var_mom",
                    "x": 770, "y": 40, "w": 350, "h": 140,
                    "type": "card",
                    "projections": {"Values": [{"entity": "_Medidas", "property": "Variación MoM %", "isMeasure": True}]}
                },
                # Card 4: Total Suscriptores
                {
                    "id": "card_suscriptores",
                    "x": 1140, "y": 40, "w": 350, "h": 140,
                    "type": "card",
                    "projections": {"Values": [{"entity": "_Medidas", "property": "Total Suscriptores", "isMeasure": True}]}
                },
                # Card 5: Efectividad Cobranza %
                {
                    "id": "card_efectividad",
                    "x": 1510, "y": 40, "w": 380, "h": 140,
                    "type": "card",
                    "projections": {"Values": [{"entity": "_Medidas", "property": "Efectividad Cobranza %", "isMeasure": True}]}
                },
                # Chart 1: Evolución Temporal
                {
                    "id": "chart_evolucion",
                    "x": 30, "y": 210, "w": 960, "h": 460,
                    "type": "lineClusteredColumnComboChart",
                    "projections": {
                        "Category": [{"entity": "dim_calendario", "property": "Periodo", "isMeasure": False}],
                        "Y": [{"entity": "_Medidas", "property": "Facturación Total", "isMeasure": True}],
                        "Y2": [{"entity": "_Medidas", "property": "Facturación Neta", "isMeasure": True}]
                    }
                },
                # Chart 2: Ciclos de Facturación
                {
                    "id": "chart_ciclos",
                    "x": 1010, "y": 210, "w": 420, "h": 460,
                    "type": "donutChart",
                    "projections": {
                        "Category": [{"entity": "dim_ciclos_facturacion", "property": "codigo_ciclo", "isMeasure": False}],
                        "Y": [{"entity": "_Medidas", "property": "Facturación Neta", "isMeasure": True}]
                    }
                },
                # Chart 3: Segmento Comercial
                {
                    "id": "chart_segmentos",
                    "x": 1450, "y": 210, "w": 440, "h": 460,
                    "type": "clusteredBarChart",
                    "projections": {
                        "Category": [{"entity": "dim_planes", "property": "segmento", "isMeasure": False}],
                        "Y": [{"entity": "_Medidas", "property": "Total Cargo Fijo", "isMeasure": True}, {"entity": "_Medidas", "property": "Total Consumo Extra", "isMeasure": True}]
                    }
                },
                # Table 1: Detalle por Plan
                {
                    "id": "tabla_planes",
                    "x": 30, "y": 690, "w": 1860, "h": 360,
                    "type": "tableEx",
                    "projections": {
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
                    }
                }
            ]
        },
        {
            "id": "page_02_auditoria",
            "displayName": "🛡️ Revenue Assurance & Auditoría",
            "visuals": [
                # Card 1: Tasa Error
                {
                    "id": "card_tasa_error",
                    "x": 30, "y": 40, "w": 440, "h": 140,
                    "type": "card",
                    "projections": {"Values": [{"entity": "_Medidas", "property": "Tasa Error Tasación %", "isMeasure": True}]}
                },
                # Card 2: Total Notas Crédito
                {
                    "id": "card_total_nc",
                    "x": 490, "y": 40, "w": 440, "h": 140,
                    "type": "card",
                    "projections": {"Values": [{"entity": "_Medidas", "property": "Total Notas Crédito", "isMeasure": True}]}
                },
                # Card 3: Total CDRs Tasados
                {
                    "id": "card_total_cdrs",
                    "x": 950, "y": 40, "w": 440, "h": 140,
                    "type": "card",
                    "projections": {"Values": [{"entity": "_Medidas", "property": "Total CDRs Tasados", "isMeasure": True}]}
                },
                # Card 4: Total Consumo Extra
                {
                    "id": "card_total_extra",
                    "x": 1410, "y": 40, "w": 480, "h": 140,
                    "type": "card",
                    "projections": {"Values": [{"entity": "_Medidas", "property": "Total Consumo Extra", "isMeasure": True}]}
                },
                # Chart 1: Tráfico CDRs
                {
                    "id": "chart_trafico_cdrs",
                    "x": 30, "y": 210, "w": 910, "h": 460,
                    "type": "clusteredColumnChart",
                    "projections": {
                        "Category": [{"entity": "fact_consumos_cdr", "property": "tipo_trafico", "isMeasure": False}],
                        "Y": [{"entity": "fact_consumos_cdr", "property": "costo_tasado", "isMeasure": False}]
                    }
                },
                # Chart 2: Incidencias / Reclamos
                {
                    "id": "chart_incidencias",
                    "x": 960, "y": 210, "w": 930, "h": 460,
                    "type": "donutChart",
                    "projections": {
                        "Category": [{"entity": "fact_ajustes_reclamos", "property": "tipo_incidencia", "isMeasure": False}],
                        "Y": [{"entity": "fact_ajustes_reclamos", "property": "monto_reconocido", "isMeasure": False}]
                    }
                },
                # Table 1: Casos de Ajuste
                {
                    "id": "tabla_ajustes",
                    "x": 30, "y": 690, "w": 1860, "h": 360,
                    "type": "tableEx",
                    "projections": {
                        "Values": [
                            {"entity": "fact_ajustes_reclamos", "property": "numero_reclamo", "isMeasure": False},
                            {"entity": "fact_ajustes_reclamos", "property": "periodo_facturacion", "isMeasure": False},
                            {"entity": "fact_ajustes_reclamos", "property": "tipo_incidencia", "isMeasure": False},
                            {"entity": "fact_ajustes_reclamos", "property": "monto_reclamado", "isMeasure": False},
                            {"entity": "fact_ajustes_reclamos", "property": "monto_reconocido", "isMeasure": False},
                            {"entity": "fact_ajustes_reclamos", "property": "estado_reclamo", "isMeasure": False},
                            {"entity": "fact_ajustes_reclamos", "property": "usuario_analista", "isMeasure": False}
                        ]
                    }
                }
            ]
        },
        {
            "id": "page_03_cobranzas",
            "displayName": "💳 Cartera & Cobranzas",
            "visuals": [
                # Card 1: Monto Recaudado
                {
                    "id": "card_monto_recaudado",
                    "x": 30, "y": 40, "w": 580, "h": 140,
                    "type": "card",
                    "projections": {"Values": [{"entity": "_Medidas", "property": "Monto Recaudado", "isMeasure": True}]}
                },
                # Card 2: Cartera en Mora
                {
                    "id": "card_cartera_mora",
                    "x": 640, "y": 40, "w": 580, "h": 140,
                    "type": "card",
                    "projections": {"Values": [{"entity": "_Medidas", "property": "Cartera en Mora", "isMeasure": True}]}
                },
                # Card 3: Promedio Días Mora
                {
                    "id": "card_dias_mora",
                    "x": 1250, "y": 40, "w": 640, "h": 140,
                    "type": "card",
                    "projections": {"Values": [{"entity": "_Medidas", "property": "Promedio Días Mora", "isMeasure": True}]}
                },
                # Chart 1: Morosidad por Región
                {
                    "id": "chart_mora_region",
                    "x": 30, "y": 210, "w": 910, "h": 460,
                    "type": "clusteredBarChart",
                    "projections": {
                        "Category": [{"entity": "dim_clientes", "property": "region", "isMeasure": False}],
                        "Y": [{"entity": "_Medidas", "property": "Cartera en Mora", "isMeasure": True}]
                    }
                },
                # Chart 2: Estado de Factura por Ciclo
                {
                    "id": "chart_estado_ciclo",
                    "x": 960, "y": 210, "w": 930, "h": 460,
                    "type": "hundredPercentStackedColumnChart",
                    "projections": {
                        "Category": [{"entity": "dim_ciclos_facturacion", "property": "codigo_ciclo", "isMeasure": False}],
                        "Series": [{"entity": "fact_facturas_emitidas", "property": "estado_factura", "isMeasure": False}],
                        "Y": [{"entity": "_Medidas", "property": "Facturación Total", "isMeasure": True}]
                    }
                },
                # Table 1: Resumen por Segmento Cliente
                {
                    "id": "tabla_mora_cliente",
                    "x": 30, "y": 690, "w": 1860, "h": 360,
                    "type": "tableEx",
                    "projections": {
                        "Values": [
                            {"entity": "dim_clientes", "property": "segmento_cliente", "isMeasure": False},
                            {"entity": "dim_clientes", "property": "region", "isMeasure": False},
                            {"entity": "_Medidas", "property": "Total Suscriptores", "isMeasure": True},
                            {"entity": "_Medidas", "property": "Facturación Total", "isMeasure": True},
                            {"entity": "_Medidas", "property": "Monto Recaudado", "isMeasure": True},
                            {"entity": "_Medidas", "property": "Cartera en Mora", "isMeasure": True},
                            {"entity": "_Medidas", "property": "Efectividad Cobranza %", "isMeasure": True},
                            {"entity": "_Medidas", "property": "Promedio Días Mora", "isMeasure": True}
                        ]
                    }
                }
            ]
        }
    ]

    for p in pages_config:
        page_folder = os.path.join(pages_dir, p["id"])
        visuals_dir = os.path.join(page_folder, "visuals")
        os.makedirs(visuals_dir, exist_ok=True)

        # Crear page.json
        page_json = {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
            "name": p["id"],
            "displayName": p["displayName"],
            "displayOption": "FitToPage",
            "height": 1080,
            "width": 1920
        }
        with open(os.path.join(page_folder, "page.json"), "w", encoding="utf-8") as f:
            json.dump(page_json, f, indent=2, ensure_ascii=False)

        # Crear cada visual container
        for v in p["visuals"]:
            v_folder = os.path.join(visuals_dir, v["id"])
            os.makedirs(v_folder, exist_ok=True)

            projections_dict = {}
            for role_name, field_list in v["projections"].items():
                projections_dict[role_name] = []
                for item in field_list:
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
                    projections_dict[role_name].append({
                        "field": field_obj,
                        "queryRef": f"{item['entity']}.{item['property']}"
                    })

            visual_container = {
                "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.1.0/schema.json",
                "name": v["id"],
                "position": {
                    "x": v["x"],
                    "y": v["y"],
                    "width": v["w"],
                    "height": v["h"],
                    "z": 1000
                },
                "visual": {
                    "visualType": v["type"],
                    "query": {
                        "queryState": projections_dict
                    }
                }
            }

            with open(os.path.join(v_folder, "visual.json"), "w", encoding="utf-8") as f:
                json.dump(visual_container, f, indent=2, ensure_ascii=False)

    print("✔ [SUCCESS] 3 Páginas ejecutivas con 21 visualizaciones PBIR creadas exitosamente.")

if __name__ == "__main__":
    build_pbir_report()
