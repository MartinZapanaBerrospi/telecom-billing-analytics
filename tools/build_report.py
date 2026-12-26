"""Genera el informe de Power BI (PBIR) de powerbi/telecom_analytics.Report.

Escribe el tema, las páginas y sus visuales desde este archivo, así que el tablero se puede revisar
y regenerar como código. Sigue el estándar gerencial común a los tableros del portafolio:

1. El título de cada página es la conclusión, no el tema.
2. Sin recuadros de texto: a lo sumo una línea «Acción: …».
3. La barra clave en color y el resto en gris.
4. Tarjetas con valor, dirección, color y comparación.
5. El detalle va en tooltips y en páginas de detalle (drill-through), no en tablas largas.
6. Tablas de pocas filas, con formato condicional.
7. Líneas rectas o columnas desde cero, nunca curvas suavizadas.
8. El mismo tema y la misma grilla que los otros tableros (lienzo 1280 × 720, márgenes de 24 px).

Uso:
    python tools/build_report.py

Power BI Desktop reescribe los archivos al guardar (fin de línea CRLF, orden de claves). Antes de
cada commit conviene regenerar con este script para que el diff muestre solo cambios reales.
"""

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = "telecom_analytics"
REPORT = ROOT / "powerbi" / f"{NAME}.Report"
BASE_THEME = "Fluent2-CY26SU08"
THEME_NAME = "Telecom_Billing.json"
VERSIONS = {"visual": "2.12.0", "report": "3.4.0", "page": "2.3.1"}

# Paleta y tipografía del portafolio (mismos valores que el tema SBS_Risk.json del proyecto de referencia).
INK, MUTED, FAINT = "#0b0b0b", "#52514e", "#8a8984"
PAGE, PANEL, GRID = "#fcfcfb", "#f3f2ef", "#e4e3df"
BLUE, RED, GREEN = "#2a78d6", "#e34948", "#008300"
GRAY, GRAY_LIGHT = "#a8a7a2", "#d6d5d0"

THEME = {
    "name": "Telecom_Billing",
    "dataColors": ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#4a3aa7", "#e34948"],
    "background": PAGE,
    "foreground": INK,
    "tableAccent": BLUE,
    "good": GREEN,
    "bad": RED,
    "neutral": FAINT,
    "textClasses": {
        "label": {"fontFace": "Segoe UI", "color": MUTED, "fontSize": 9},
        "title": {"fontFace": "Segoe UI Semibold", "color": INK, "fontSize": 11},
        "header": {"fontFace": "Segoe UI Semibold", "color": INK, "fontSize": 12},
        "callout": {"fontFace": "Segoe UI Semibold", "color": INK, "fontSize": 24},
    },
    "visualStyles": {
        "page": {"*": {
            "background": [{"color": {"solid": {"color": PAGE}}, "transparency": 0}],
            "outspace": [{"color": {"solid": {"color": PAGE}}}],
        }},
        "tableEx": {"*": {
            "grid": [{"gridHorizontal": True, "gridHorizontalColor": {"solid": {"color": GRID}}, "gridVertical": False}],
            "columnHeaders": [{"backColor": {"solid": {"color": PAGE}}}],
            "values": [{"backColorPrimary": {"solid": {"color": PAGE}}, "backColorSecondary": {"solid": {"color": PANEL}}}],
        }},
    },
}

FOOTER = ("Datos sintéticos generados por src/generator.py (semilla 42): no corresponden a ninguna operadora real. "
          "Recibos emitidos de setiembre 2025 a febrero 2026, montos con IGV. "
          "Elaboración propia: github.com/MartinZapanaBerrospi/telecom-billing-analytics")


# ---------------------------------------------------------------------------------------------
# Piezas PBIR
# ---------------------------------------------------------------------------------------------

def lit(value: str) -> dict:
    return {"expr": {"Literal": {"Value": value}}}


def text(value: str) -> dict:
    return lit("'" + value.replace("'", "''") + "'")


def color(hex_code: str) -> dict:
    return {"solid": {"color": lit(f"'{hex_code}'")}}


def measure_ref(name: str) -> dict:
    return {"Measure": {"Expression": {"SourceRef": {"Entity": "_Medidas"}}, "Property": name}}


def color_from(measure_name: str) -> dict:
    """Color que devuelve una medida (formato condicional por valor de campo)."""
    return {"solid": {"color": {"expr": measure_ref(measure_name)}}}


def measure(name: str, display: str | None = None) -> dict:
    p = {"field": measure_ref(name), "queryRef": f"_Medidas.{name}", "nativeQueryRef": name}
    if display:
        p["displayName"] = display
    return p


def column_ref(entity: str, prop: str) -> dict:
    return {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def column(entity: str, prop: str, display: str | None = None, active: bool = False) -> dict:
    p = {"field": column_ref(entity, prop), "queryRef": f"{entity}.{prop}", "nativeQueryRef": prop}
    if display:
        p["displayName"] = display
    if active:
        p["active"] = True
    return p


def sort_by(projection: dict, direction: str = "Descending") -> dict:
    return {"sort": [{"field": projection["field"], "direction": direction}]}


def off(*names: str) -> dict:
    return {n: [{"properties": {"show": lit("false")}}] for n in names}


def container(title: str | None = None, background: bool = False, title_size: int = 11) -> dict:
    objects = {
        "background": [{"properties": {"show": lit("true" if background else "false"),
                                       **({"color": color(PANEL), "transparency": lit("0D")} if background else {})}}],
        **off("border", "dropShadow", "subTitle", "title"),
    }
    if title:
        objects["title"] = [{"properties": {
            "show": lit("true"), "text": text(title), "fontSize": lit(f"{title_size}D"),
            "fontColor": color(INK), "bold": lit("false"), "fontFamily": text("Segoe UI Semibold")}}]
    return objects


def position(x, y, w, h) -> dict:
    return {"x": x, "y": y, "z": 0, "height": h, "width": w, "tabOrder": 0}


def visual(name: str, pos: dict, body: dict, filters: list | None = None) -> dict:
    v = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.12.0/schema.json",
        "name": name, "position": pos, "visual": body,
    }
    if filters:
        v["filterConfig"] = {"filters": filters}
    return v


def run(value: str, size: int, hex_code: str, bold: bool = False) -> dict:
    return {"value": value, "textStyle": {"fontFamily": "Segoe UI Semibold" if bold else "Segoe UI",
                                          "fontSize": f"{size}pt", "color": hex_code}}


def textbox(name, x, y, w, h, paragraphs) -> dict:
    """paragraphs: lista de párrafos; cada párrafo es una lista de runs (ver run())."""
    return visual(name, position(x, y, w, h), {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": [{"textRuns": p} for p in paragraphs]}}]},
        "visualContainerObjects": container(),
    })


def header(conclusion: str, context: str) -> dict:
    """Título-conclusión (máx. ~12 palabras) y una línea de contexto."""
    return textbox("titulo", 24, 12, 1232, 64, [[run(conclusion, 20, INK, True)], [run(context, 11, MUTED)]])


def action(text_value: str) -> dict:
    return textbox("accion", 24, 646, 1232, 32, [[run("Acción: ", 11, INK, True), run(text_value, 11, INK)]])


def footer() -> dict:
    return textbox("pie", 24, 688, 1232, 26, [[run(FOOTER, 8, FAINT)]])


def card(name, x, y, w, h, measure_name, label, value_color=INK, size=20) -> dict:
    labels = {"fontSize": lit(f"{size}D"), "fontFamily": text("Segoe UI Semibold"),
              "labelDisplayUnits": lit("1D"), "color": color(value_color)}
    return visual(name, position(x, y, w, h), {
        "visualType": "card",
        "query": {"queryState": {"Values": {"projections": [measure(measure_name)]}}},
        "objects": {"labels": [{"properties": labels}], **off("categoryLabels")},
        "visualContainerObjects": {**container(background=True), "title": [{"properties": {
            "show": lit("true"), "text": text(label), "fontSize": lit("10D"), "fontColor": color(MUTED),
            "bold": lit("false"), "fontFamily": text("Segoe UI")}}]},
    })


def note_card(name, x, y, w, h, measure_name, static_color=None, color_measure=None) -> dict:
    """Línea de comparación bajo una tarjeta: texto de una medida, en el color de su dirección."""
    fill = color_from(color_measure) if color_measure else color(static_color)
    return visual(name, position(x, y, w, h), {
        "visualType": "card",
        "query": {"queryState": {"Values": {"projections": [measure(measure_name)]}}},
        "objects": {"labels": [{"properties": {"fontSize": lit("11D"), "fontFamily": text("Segoe UI Semibold"),
                                               "color": fill}}], **off("categoryLabels")},
        "visualContainerObjects": container(background=True),
    })


def kpi(slot: int, key: str, value_measure: str, label: str, note_measure: str,
        note_color: str | None = None, note_color_measure: str | None = None) -> list:
    """Tarjeta de KPI en la posición slot (0-3) de la fila superior: valor + comparación."""
    x = 24 + slot * 312
    return [card(f"kpi_{key}", x, 84, 296, 88, value_measure, label),
            note_card(f"kpi_{key}_comparacion", x, 172, 296, 46, note_measure, note_color, note_color_measure)]


def selector_measure(name: str) -> dict:
    return {"metadata": f"_Medidas.{name}"}


ALL_POINTS = {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}


def chart(name, kind, x, y, w, h, chart_title, category, values, *, sort=None, tooltips=None,
          fills=None, fill_measure=None, label_series=None, legend=False, value_axis=True,
          percent_axis=False) -> dict:
    """Gráfico de barras o columnas desde cero, sin líneas de cuadrícula verticales.

    fills: {medida: color} para series fijas; fill_measure: medida que devuelve el color de cada barra.
    label_series: medidas SIN etiqueta (None = todas llevan etiqueta).
    """
    state = {"Category": {"projections": [category]}, "Y": {"projections": values}}
    if tooltips:
        state["Tooltips"] = {"projections": tooltips}
    query = {"queryState": state}
    if sort:
        query["sortDefinition"] = sort
    value_axis_props = {"show": lit("true" if value_axis else "false"), "showAxisTitle": lit("false"),
                        "gridlineShow": lit("false"), "labelColor": color(FAINT), "fontSize": lit("9D"),
                        "start": lit("0D")}
    if percent_axis:
        value_axis_props["end"] = lit("1D")
    objects = {
        "categoryAxis": [{"properties": {"showAxisTitle": lit("false"), "gridlineShow": lit("false"),
                                         "labelColor": color(MUTED), "fontSize": lit("10D"),
                                         "axisType": text("Categorical"), "concatenateLabels": lit("false")}}],
        "valueAxis": [{"properties": value_axis_props}],
        "legend": [{"properties": {"show": lit("true" if legend else "false"), "position": text("Top"),
                                   "fontSize": lit("10D"), "labelColor": color(MUTED)}}],
    }
    label_props = {"show": lit("true"), "fontSize": lit("10D"), "color": color(INK), "labelDisplayUnits": lit("1D")}
    if label_series is None:
        objects["labels"] = [{"properties": label_props}]
    else:
        objects["labels"] = [{"properties": {**label_props, "color": color("#ffffff"), "fontSize": lit("11D")}}] + [
            {"properties": {"show": lit("false")}, "selector": selector_measure(m)} for m in label_series]
    data_points = []
    if fills and len(fills) == 1:
        data_points.append({"properties": {"fill": color(next(iter(fills.values())))}, "selector": ALL_POINTS})
    elif fills:
        data_points += [{"properties": {"fill": color(c)}, "selector": selector_measure(m)} for m, c in fills.items()]
    if fill_measure:
        data_points.append({"properties": {"fill": color_from(fill_measure)}, "selector": ALL_POINTS})
    if data_points:
        objects["dataPoint"] = data_points
    return visual(name, position(x, y, w, h), {
        "visualType": kind, "query": query, "objects": objects,
        "visualContainerObjects": container(chart_title),
        "drillFilterOtherVisuals": True,
    })


def table(name, x, y, w, h, table_title, projections, *, sort=None, widths=None, colors=None, font=10) -> dict:
    """widths: ancho en píxeles de cada columna; colors: {queryRef de la columna: medida que da su color}."""
    query = {"queryState": {"Values": {"projections": projections}}}
    if sort:
        query["sortDefinition"] = sort
    objects = {
        "columnHeaders": [{"properties": {"fontSize": lit(f"{font}D"), "fontColor": color(MUTED),
                                          "wordWrap": lit("true"), "fontFamily": text("Segoe UI Semibold")}}],
        "values": [{"properties": {"fontSize": lit(f"{font}D"), "wordWrap": lit("false")}}],
        "total": [{"properties": {"totals": lit("false")}}],
    }
    if colors:
        objects["values"] += [{"properties": {"fontColor": color_from(m)},
                               "selector": {**ALL_POINTS, "metadata": ref}} for ref, m in colors.items()]
    if widths:
        assert len(widths) == len(projections) and sum(widths) <= w - 24, name
        objects["columnWidth"] = [{"properties": {"value": lit(f"{width}D")}, "selector": {"metadata": p["queryRef"]}}
                                  for p, width in zip(projections, widths)]
    return visual(name, position(x, y, w, h), {
        "visualType": "tableEx", "query": query, "objects": objects,
        "visualContainerObjects": container(table_title),
    })


def back_button() -> dict:
    return visual("volver", position(1136, 20, 120, 36), {
        "visualType": "actionButton",
        "objects": {
            "icon": [{"properties": {"shapeType": text("back"), "lineColor": color(BLUE)}}],
            "text": [{"properties": {"show": lit("true"), "text": text("Volver"), "fontColor": color(BLUE),
                                     "fontSize": lit("11D")}}],
            "outline": [{"properties": {"show": lit("false")}}],
            "fill": [{"properties": {"show": lit("false")}}],
        },
        "visualContainerObjects": {
            **container(),
            "visualLink": [{"properties": {"show": lit("true"), "type": text("Back")}}],
        },
    })


# ---------------------------------------------------------------------------------------------
# Campos de uso frecuente
# ---------------------------------------------------------------------------------------------

MES = column("dim_calendario", "Mes", "Mes", active=True)
SEGMENTO = column("dim_clientes", "segmento_cliente", "Segmento", active=True)
REGION = column("dim_clientes", "region", "Región", active=True)
INCIDENCIA = column("fact_ajustes_reclamos", "Incidencia", "Tipo de incidencia", active=True)
TRAMO = column("fact_facturas_emitidas", "Tramo de atraso", "Días de atraso", active=True)


# ---------------------------------------------------------------------------------------------
# Páginas
# ---------------------------------------------------------------------------------------------

p1 = {"name": "page_01_resumen", "displayName": "1. Resumen", "visuals": [
    header("Se cobró el 77 % de lo facturado",
           "Resumen ejecutivo · recibos emitidos de setiembre 2025 a febrero 2026 · datos sintéticos"),
    *kpi(0, "efectividad", "Efectividad Cobranza %", "Efectividad de cobranza", "Texto Sin Cobrar", RED),
    *kpi(1, "facturado", "KPI Facturado", "Facturado en 6 meses", "Texto Variación Facturado",
         note_color_measure="Color Variación Facturado"),
    *kpi(2, "vencido", "KPI Cartera en Mora", "Vencido sin pagar", "Texto Mora sobre Facturado", RED),
    *kpi(3, "notas_credito", "KPI Notas de Crédito", "Notas de crédito por reclamos", "Texto NC sobre Facturado", MUTED),
    chart("composicion_mensual", "columnChart", 24, 228, 808, 410,
          "Cada mes se cobra cerca de tres cuartos de lo facturado (% de lo facturado)",
          MES,
          [measure("% Cobrado", "Cobrado"), measure("% Vencido", "Vencido"),
           measure("% Por Vencer o en Reclamo", "Por vencer o en reclamo")],
          sort=sort_by(MES, "Ascending"),
          tooltips=[measure("Facturación Total", "Facturado"), measure("Monto Recaudado", "Cobrado (S/)"),
                    measure("Cartera en Mora", "Vencido (S/)")],
          fills={"% Cobrado": BLUE, "% Vencido": RED, "% Por Vencer o en Reclamo": GRAY_LIGHT},
          label_series=["% Por Vencer o en Reclamo"], legend=True, value_axis=False, percent_axis=True),
    table("tabla_segmentos", 848, 228, 408, 410, "Por segmento · S/ millones (clic derecho: detalle)", [
        column("dim_clientes", "segmento_cliente", "Segmento"),
        measure("Facturado (S/ millones)", "Facturado"),
        measure("Efectividad Cobranza %", "Cobrado"),
        measure("% Facturado en Mora", "Vencido"),
    ], sort=sort_by(measure("Facturado (S/ millones)")), widths=[110, 104, 80, 80],
        colors={"_Medidas.% Facturado en Mora": "Color Mora vs Total"}, font=12),
    action("el problema no es cuánto se factura, sino cuánto se cobra (ver la página 3)."),
    footer(),
]}

p2 = {"name": "page_02_auditoria", "displayName": "2. Conciliación y tasación", "visuals": [
    header("La sobrefacturación de datos explica el 43 % de las notas de crédito",
           "Conciliación de consumos (CDR) contra lo facturado · notas de crédito reconocidas por reclamos"),
    *kpi(0, "notas_credito", "KPI Notas de Crédito", "Notas de crédito reconocidas", "Texto NC sobre Facturado", MUTED),
    *kpi(1, "sobrefacturacion", "KPI Sobrefacturación Datos", "Por sobrefacturación de datos",
         "Texto Sobrefacturación", RED),
    *kpi(2, "reclamos", "Total Reclamos Registrados", "Reclamos registrados", "Texto Reclamos Procedentes", MUTED),
    *kpi(3, "descuadrados", "Recibos Descuadrados", "Recibos descuadrados frente a sus CDR",
         "Texto Recibos Descuadrados", MUTED),
    chart("nc_por_incidencia", "clusteredBarChart", 24, 228, 808, 410,
          "Notas de crédito por tipo de incidencia (S/ miles) · clic derecho: ver detalle",
          INCIDENCIA, [measure("Notas de Crédito (S/ miles)", "Notas de crédito (S/ miles)")],
          sort=sort_by(measure("Notas de Crédito (S/ miles)")),
          tooltips=[measure("% de las Notas de Crédito", "% del total"),
                    measure("Total Reclamos Registrados", "Reclamos"),
                    measure("% Reconocido del Reclamado", "Reconocido del monto reclamado")],
          fill_measure="Color Incidencia", value_axis=False),
    chart("nc_mensual", "clusteredColumnChart", 848, 228, 408, 184,
          "Se repite cada mes: notas de crédito / facturado",
          MES, [measure("Tasa Error Tasación %", "Notas de crédito / facturado")],
          sort=sort_by(MES, "Ascending"),
          tooltips=[measure("Total Notas Crédito", "Notas de crédito (S/)"), measure("Facturación Total", "Facturado")],
          fills={"Tasa Error Tasación %": GRAY}, value_axis=False),
    table("tabla_reclamos", 848, 420, 408, 218, "Resultado de los reclamos", [
        column("fact_ajustes_reclamos", "Estado del reclamo", "Estado"),
        measure("Total Reclamos Registrados", "Reclamos"),
        measure("Notas de Crédito (S/ miles)", "S/ miles"),
    ], sort=sort_by(measure("Total Reclamos Registrados")), widths=[150, 80, 150],
        colors={"_Medidas.Total Reclamos Registrados": "Color Estado Reclamo"}, font=10),
    action("corregir la regla de tasación de datos antes de emitir el recibo evitaría casi la mitad de las notas de crédito."),
    footer(),
]}

p3 = {"name": "page_03_cobranzas", "displayName": "3. Cobranza", "visuals": [
    header("S/ 1,36 millones en mora, con 56 días promedio de atraso",
           "Cobranza · deuda vencida por antigüedad y por región"),
    *kpi(0, "recaudado", "KPI Cobrado", "Cobrado", "Texto Recaudado", MUTED),
    *kpi(1, "mora", "KPI Cartera en Mora", "Cartera en mora", "Texto Mora sobre Facturado", RED),
    *kpi(2, "dias", "Promedio Días Mora", "Días promedio de atraso", "Texto Días Mora", MUTED),
    *kpi(3, "mora_30", "KPI Mora Más de 30 Días", "Mora con más de 30 días de atraso", "Texto Mora más de 30", RED),
    chart("mora_por_tramo", "clusteredColumnChart", 24, 228, 616, 410,
          "Tres de cada cuatro soles vencidos tienen entre 31 y 90 días (S/ miles)",
          TRAMO, [measure("Cartera en Mora (S/ miles)", "Cartera en mora (S/ miles)")],
          sort=sort_by(TRAMO, "Ascending"),
          tooltips=[measure("% de la Mora", "% de la mora"), measure("Recibos Vencidos", "Recibos vencidos")],
          fill_measure="Color Tramo", value_axis=False),
    chart("mora_por_region", "clusteredBarChart", 656, 228, 600, 410,
          "Mora / facturado por región: ninguna se aparta (clic derecho: detalle)",
          REGION, [measure("% Facturado en Mora", "Mora / facturado")],
          sort=sort_by(measure("% Facturado en Mora")),
          tooltips=[measure("Cartera en Mora", "Cartera en mora"), measure("Promedio Días Mora", "Días promedio"),
                    measure("Recibos Vencidos", "Recibos vencidos")],
          fills={"% Facturado en Mora": GRAY}, value_axis=False),
    action("como ninguna región concentra la mora, mejorar el proceso: gestionar la deuda antes de los 30 días de atraso."),
    footer(),
]}


def drill_page(name, display, field_entity, field_prop, conclusion, context, cards, visuals) -> dict:
    """Página de detalle (drill-through), oculta en modo lectura y con botón para volver."""
    filter_name = f"filtro_{name}"
    row = []
    for slot, (key, measure_name, label) in enumerate(cards):
        x = 24 + slot * 312
        row.append(card(f"kpi_{key}", x, 78, 296, 90, measure_name, label, size=16 if slot == 0 else 18))
    return {
        "name": name, "displayName": display, "hidden": True,
        "drillthrough": {"filter": filter_name, "field": column_ref(field_entity, field_prop)},
        "visuals": [header(conclusion, context), back_button(), *row, *visuals, footer()],
    }


d1 = drill_page("d1_segmento", "Detalle: segmento", "dim_clientes", "segmento_cliente",
                "Detalle del segmento: facturación y cobro por plan",
                "Página de detalle · se abre desde la tabla de segmentos de la página 1", [
    ("seleccion", "Selección Segmento", "Segmento elegido"),
    ("facturado", "KPI Facturado", "Facturado"),
    ("efectividad", "Efectividad Cobranza %", "Efectividad de cobranza"),
    ("vencido", "% Facturado en Mora", "Vencido sobre lo facturado"),
], [
    table("tabla_planes", 24, 170, 1232, 304, "Por plan", [
        column("dim_planes", "nombre_plan", "Plan"),
        column("dim_planes", "tipo_servicio", "Servicio"),
        measure("Recibos Emitidos", "Recibos"),
        measure("Facturado (S/ millones)", "Facturado (S/ M)"),
        measure("Efectividad Cobranza %", "Cobrado"),
        measure("% Facturado en Mora", "Vencido"),
        measure("Tasa Error Tasación %", "Notas de crédito / facturado"),
    ], sort=sort_by(measure("Facturado (S/ millones)")), widths=[330, 160, 110, 150, 120, 120, 200],
        colors={"_Medidas.% Facturado en Mora": "Color Mora vs Total"}, font=9),
    table("tabla_ciclos", 24, 486, 1232, 190, "Por ciclo de facturación", [
        column("dim_ciclos_facturacion", "Ciclo", "Ciclo"),
        measure("Recibos Emitidos", "Recibos"),
        measure("Facturado (S/ millones)", "Facturado (S/ M)"),
        measure("Efectividad Cobranza %", "Cobrado"),
        measure("% Facturado en Mora", "Vencido"),
    ], sort=sort_by(measure("Facturado (S/ millones)")), widths=[520, 130, 170, 140, 140],
        colors={"_Medidas.% Facturado en Mora": "Color Mora vs Total"}, font=9),
])

d2 = drill_page("d2_incidencia", "Detalle: incidencia", "fact_ajustes_reclamos", "Incidencia",
                "Detalle de la incidencia: reclamos de mayor monto reconocido",
                "Página de detalle · se abre desde el gráfico de incidencias de la página 2", [
    ("seleccion", "Selección Incidencia", "Incidencia elegida"),
    ("reclamos", "Total Reclamos Registrados", "Reclamos"),
    ("reconocido", "KPI Notas de Crédito", "Reconocido en notas de crédito"),
    ("procedentes", "Reclamos Procedentes %", "Proceden total o parcialmente"),
], [
    table("tabla_reclamos", 24, 170, 1232, 468, "Reclamos, de mayor a menor monto reconocido", [
        column("fact_ajustes_reclamos", "numero_reclamo", "Reclamo"),
        column("fact_ajustes_reclamos", "Mes del reclamo", "Mes"),
        column("fact_ajustes_reclamos", "Estado del reclamo", "Estado"),
        measure("Monto Reclamado", "Reclamado (S/)"),
        measure("Total Monto Ajustado NC", "Reconocido (S/)"),
        measure("% Reconocido del Reclamado", "Reconocido / reclamado"),
    ], sort=sort_by(measure("Total Monto Ajustado NC")), widths=[220, 120, 200, 200, 200, 220],
        font=11),
])

d3 = drill_page("d3_region", "Detalle: región", "dim_clientes", "region",
                "Detalle de la región: clientes con mayor deuda vencida",
                "Página de detalle · se abre desde el gráfico de regiones de la página 3", [
    ("seleccion", "Selección Región", "Región elegida"),
    ("mora", "KPI Cartera en Mora", "Cartera en mora"),
    ("tasa", "% Facturado en Mora", "Mora sobre lo facturado"),
    ("dias", "Promedio Días Mora", "Días promedio de atraso"),
], [
    table("tabla_clientes", 24, 170, 1232, 468, "Clientes con recibos vencidos, de mayor a menor deuda", [
        column("dim_clientes", "nombre_completo", "Cliente"),
        column("dim_clientes", "segmento_cliente", "Segmento"),
        measure("Recibos Vencidos", "Recibos vencidos"),
        measure("Cartera en Mora", "Deuda vencida (S/)"),
        measure("Promedio Días Mora", "Días promedio de atraso"),
    ], sort=sort_by(measure("Cartera en Mora")), widths=[380, 180, 180, 220, 220],
        font=11),
])

PAGES = [p1, p2, p3, d1, d2, d3]


# ---------------------------------------------------------------------------------------------
# Escritura
# ---------------------------------------------------------------------------------------------

def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def page_json(page: dict) -> dict:
    data = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
        "name": page["name"],
        "displayName": page["displayName"],
        "displayOption": "FitToPage",
        "height": 720,
        "width": 1280,
    }
    drill = page.get("drillthrough")
    if drill:
        data["filterConfig"] = {"filters": [{
            "name": drill["filter"], "field": drill["field"], "type": "Categorical", "howCreated": "Drillthrough"}]}
        data["pageBinding"] = {"name": f"enlace_{page['name']}", "type": "Drillthrough", "referenceScope": "Default",
                               "parameters": [{"name": f"parametro_{page['name']}", "boundFilter": drill["filter"],
                                               "fieldExpr": drill["field"]}]}
    if page.get("hidden"):
        data["visibility"] = "HiddenInViewMode"
    return data


def main() -> None:
    definition = REPORT / "definition"
    pages_dir = definition / "pages"
    if pages_dir.exists():
        shutil.rmtree(pages_dir)

    write_json(definition / "report.json", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.3.0/schema.json",
        "themeCollection": {
            "baseTheme": {"name": BASE_THEME, "reportVersionAtImport": VERSIONS, "type": "SharedResources"},
            "customTheme": {"name": THEME_NAME, "reportVersionAtImport": VERSIONS, "type": "RegisteredResources"},
        },
        "objects": {
            "section": [{"properties": {"verticalAlignment": lit("'Top'")}}],
            "outspacePane": [{"properties": {"expanded": lit("false")}}],
        },
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources",
             "items": [{"name": BASE_THEME, "path": f"BaseThemes/{BASE_THEME}.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources",
             "items": [{"name": THEME_NAME, "path": THEME_NAME, "type": "CustomTheme"}]},
        ],
        "settings": {
            "useStylableVisualContainerHeader": True,
            "exportDataMode": "AllowSummarized",
            "defaultDrillFilterOtherVisuals": True,
            "allowChangeFilterTypes": True,
            "useEnhancedTooltips": True,
            "useDefaultAggregateDisplayName": True,
        },
    })
    write_json(REPORT / "StaticResources" / "RegisteredResources" / THEME_NAME, THEME)

    order = []
    for page in PAGES:
        order.append(page["name"])
        write_json(pages_dir / page["name"] / "page.json", page_json(page))
        for z, v in enumerate(page["visuals"]):
            v["position"]["z"] = z * 1000
            v["position"]["tabOrder"] = z * 1000
            write_json(pages_dir / page["name"] / "visuals" / v["name"] / "visual.json", v)
    write_json(pages_dir / "pages.json", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
        "pageOrder": order,
        "activePageName": order[0],      # el informe publicado abre en la página activa
    })
    n = sum(len(p["visuals"]) for p in PAGES)
    print(f"Informe: {len(PAGES)} páginas, {n} visuales -> {REPORT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
