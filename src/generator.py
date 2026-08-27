# -*- coding: utf-8 -*-
"""
Generador de Datos Sintéticos Realistas de Telecomunicaciones (Claro Perú Simulation)
Autor: Martín Zapana Berrospi
"""
import random
import datetime
import pandas as pd
import numpy as np
from pathlib import Path

random.seed(42)
np.random.seed(42)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

def generar_dataset(num_clientes=5000):
    print(f"[*] Generando catálogo dimensional y {num_clientes} clientes...")

    # 1. Dimensión Ciclos
    ciclos_data = [
        {"id_ciclo": 1, "codigo_ciclo": "C01", "dia_corte": 1, "dia_emision": 3, "dias_gracia_venc": 15, "descripcion": "Ciclo 01 - Cierre Primer Día"},
        {"id_ciclo": 2, "codigo_ciclo": "C15", "dia_corte": 15, "dia_emision": 17, "dias_gracia_venc": 15, "descripcion": "Ciclo 15 - Cierre Quincenal"},
        {"id_ciclo": 3, "codigo_ciclo": "C28", "dia_corte": 28, "dia_emision": 30, "dias_gracia_venc": 15, "descripcion": "Ciclo 28 - Cierre Fin de Mes"}
    ]
    df_ciclos = pd.DataFrame(ciclos_data)

    # 2. Dimensión Planes
    planes_data = [
        {"id_plan": 101, "codigo_plan": "MAX_ILIM_39.9", "nombre_plan": "Claro Max Ilimitado 39.90", "tipo_servicio": "Postpago Movil", "cargo_fijo_mensual": 39.90, "cuota_datos_gb": 15.0, "minutos_voz": 500, "tarifa_gb_adicional": 5.00, "es_ilimitado": "N", "vigente": "S"},
        {"id_plan": 102, "codigo_plan": "MAX_ILIM_59.9", "nombre_plan": "Claro Max Ilimitado 59.90", "tipo_servicio": "Postpago Movil", "cargo_fijo_mensual": 59.90, "cuota_datos_gb": 40.0, "minutos_voz": 9999, "tarifa_gb_adicional": 4.50, "es_ilimitado": "N", "vigente": "S"},
        {"id_plan": 103, "codigo_plan": "MAX_ILIM_79.9", "nombre_plan": "Claro Max Ilimitado 79.90", "tipo_servicio": "Postpago Movil", "cargo_fijo_mensual": 79.90, "cuota_datos_gb": 75.0, "minutos_voz": 9999, "tarifa_gb_adicional": 4.00, "es_ilimitado": "S", "vigente": "S"},
        {"id_plan": 104, "codigo_plan": "MAX_CORP_119", "nombre_plan": "Claro Empresa Corporativo 119.90", "tipo_servicio": "Postpago Movil", "cargo_fijo_mensual": 119.90, "cuota_datos_gb": 120.0, "minutos_voz": 9999, "tarifa_gb_adicional": 3.00, "es_ilimitado": "S", "vigente": "S"},
        {"id_plan": 201, "codigo_plan": "FIBRA_150MB", "nombre_plan": "Claro Hogar Fibra 150 Mbps", "tipo_servicio": "Fibra FTTH", "cargo_fijo_mensual": 70.00, "cuota_datos_gb": 999.0, "minutos_voz": 0, "tarifa_gb_adicional": 0.00, "es_ilimitado": "S", "vigente": "S"},
        {"id_plan": 202, "codigo_plan": "FIBRA_300MB", "nombre_plan": "Claro Hogar Fibra 300 Mbps", "tipo_servicio": "Fibra FTTH", "cargo_fijo_mensual": 90.00, "cuota_datos_gb": 999.0, "minutos_voz": 0, "tarifa_gb_adicional": 0.00, "es_ilimitado": "S", "vigente": "S"},
        {"id_plan": 301, "codigo_plan": "DUO_FIBRA_TV", "nombre_plan": "Claro Dúo Fibra 300 Mbps + TV Superior", "tipo_servicio": "Duo Hogar", "cargo_fijo_mensual": 140.00, "cuota_datos_gb": 999.0, "minutos_voz": 0, "tarifa_gb_adicional": 0.00, "es_ilimitado": "S", "vigente": "S"}
    ]
    df_planes = pd.DataFrame(planes_data)

    # 3. Dimensión Clientes
    nombres = ["Juan", "Carlos", "Maria", "Ana", "Luis", "Jorge", "Rosa", "Patricia", "David", "Miguel", "Lucia", "Jose", "Diego", "Andrea", "Victor", "Fiorella", "Renzo", "Claudia"]
    apellidos = ["Quispe", "Flores", "Rodriguez", "Garcia", "Sanchez", "Rojas", "Diaz", "Torres", "Ramirez", "Vargas", "Castro", "Mendoza", "Romero", "Zapata", "Medina", "Chavez"]
    regiones = ["Lima Centro", "Lima Norte", "Lima Sur", "Lima Este", "Callao", "Arequipa", "Trujillo", "Chiclayo", "Piura", "Cusco", "Huancayo"]
    segmentos = ["Masivo", "Masivo", "Masivo", "Masivo", "Pyme", "Corporativo"]

    clientes_list = []
    for i in range(1, num_clientes + 1):
        nom = f"{random.choice(nombres)} {random.choice(apellidos)} {random.choice(apellidos)}"
        seg = random.choice(segmentos)
        doc_tipo = "RUC" if seg == "Corporativo" else ("DNI" if random.random() > 0.05 else "CE")
        num_doc = f"20{random.randint(100000000, 999999999)}" if doc_tipo == "RUC" else f"{random.randint(10000000, 99999999)}"
        f_alta = datetime.date(2022, 1, 1) + datetime.timedelta(days=random.randint(0, 1500))
        clientes_list.append({
            "id_cliente": 100000 + i,
            "nombre_completo": nom,
            "tipo_documento": doc_tipo,
            "numero_documento": num_doc,
            "segmento_cliente": seg,
            "region": random.choice(regiones),
            "correo_electronico": f"cliente_{100000+i}@mailperu.com",
            "telefono_contacto": f"9{random.randint(10000000, 99999999)}",
            "fecha_alta": f_alta.strftime("%Y-%m-%d"),
            "estado_linea": "ACTIVO" if random.random() > 0.08 else ("SUSPENDIDO" if random.random() > 0.5 else "CANCELADO"),
            "id_plan_asignado": random.choice(planes_data)["id_plan"],
            "id_ciclo_asignado": random.choice(ciclos_data)["id_ciclo"]
        })
    df_clientes = pd.DataFrame(clientes_list)

    # 4. Generación de Facturas Mensuales (6 periodos: 2026-01 a 2026-06)
    periodos = [
        ("2026-01", datetime.date(2026, 1, 1)),
        ("2026-02", datetime.date(2026, 2, 1)),
        ("2026-03", datetime.date(2026, 3, 1)),
        ("2026-04", datetime.date(2026, 4, 1)),
        ("2026-05", datetime.date(2026, 5, 1)),
        ("2026-06", datetime.date(2026, 6, 1)),
    ]

    facturas_list = []
    ajustes_list = []
    id_factura_seq = 5000001
    id_ajuste_seq = 10001

    planes_dict = {p["id_plan"]: p for p in planes_data}
    ciclos_dict = {c["id_ciclo"]: c for c in ciclos_data}

    print("[*] Generando histórico de facturas, consumos y reclamos de post facturación...")

    for periodo, base_date in periodos:
        for c in clientes_list:
            if c["estado_linea"] == "CANCELADO" and random.random() > 0.3:
                continue # No facturar cancelados antiguos

            plan = planes_dict[c["id_plan_asignado"]]
            ciclo = ciclos_dict[c["id_ciclo_asignado"]]

            # Fechas según ciclo
            f_emision = datetime.date(base_date.year, base_date.month, min(ciclo["dia_emision"], 28))
            f_venc = f_emision + datetime.timedelta(days=ciclo["dias_gracia_venc"])

            cargo_fijo = plan["cargo_fijo_mensual"]

            # Consumo adicional (gigas extras, roaming, llamadas especiales)
            tiene_extra = random.random() < 0.22
            consumo_extra = round(random.uniform(5.0, 85.0), 2) if tiene_extra else 0.0

            # Descuentos comerciales o promociones
            tiene_descuento = random.random() < 0.15
            descuento = round(random.uniform(5.0, 20.0), 2) if tiene_descuento else 0.0

            ajuste_nc = 0.0

            subtotal = max(0.0, round(cargo_fijo + consumo_extra - descuento, 2))
            igv = round(subtotal * 0.18, 2)
            total = round(subtotal + igv, 2)

            # Estado de pago
            rand_pago = random.random()
            if rand_pago < 0.82:
                estado = "PAGADA"
                f_pago = f_emision + datetime.timedelta(days=random.randint(2, 18))
                dias_mora = max(0, (f_pago - f_venc).days)
            elif rand_pago < 0.94:
                estado = "VENCIDA"
                f_pago = None
                dias_mora = random.randint(5, 60)
            elif rand_pago < 0.98:
                estado = "EN_RECLAMO"
                f_pago = None
                dias_mora = 0
            else:
                estado = "EMITIDA"
                f_pago = None
                dias_mora = 0

            factura_id = id_factura_seq
            id_factura_seq += 1

            # Generación de reclamos de post facturación (Revenue Leakage & Reclamaciones)
            if estado == "EN_RECLAMO" or (tiene_extra and random.random() < 0.12):
                motivos = ["SOBREFACTURACION_DATOS", "CARGO_DUPLICADO", "DESCUENTO_OMITIDO", "FALLA_SERVICIO"]
                motivo = random.choice(motivos)
                m_reclamado = consumo_extra if consumo_extra > 0 else round(cargo_fijo * 0.5, 2)
                procede = random.random() < 0.70
                m_reconocido = round(m_reclamado * random.uniform(0.7, 1.0), 2) if procede else 0.0

                ajustes_list.append({
                    "id_ajuste": id_ajuste_seq,
                    "numero_reclamo": f"REC-{periodo[:4]}-{id_ajuste_seq:06d}",
                    "id_factura": factura_id,
                    "id_cliente": c["id_cliente"],
                    "fecha_registro": (f_emision + datetime.timedelta(days=random.randint(1, 10))).strftime("%Y-%m-%d"),
                    "tipo_incidencia": motivo,
                    "monto_reclamado": m_reclamado,
                    "monto_reconocido": m_reconocido,
                    "estado_reclamo": "PROCEDE" if procede else "IMPROCEDENTE",
                    "usuario_analista": random.choice(["analista_ops1", "analista_ops2", "jefatura_fact"]),
                    "observaciones": f"Revisión de consumo ciclo {ciclo['codigo_ciclo']} - {motivo.replace('_', ' ')}"
                })
                id_ajuste_seq += 1
                if procede:
                    ajuste_nc = m_reconocido

            facturas_list.append({
                "id_factura": factura_id,
                "numero_recibo": f"F001-{factura_id:08d}",
                "id_cliente": c["id_cliente"],
                "id_plan": c["id_plan_asignado"],
                "id_ciclo": c["id_ciclo_asignado"],
                "periodo_facturacion": periodo,
                "fecha_emision": f_emision.strftime("%Y-%m-%d"),
                "fecha_vencimiento": f_venc.strftime("%Y-%m-%d"),
                "monto_cargo_fijo": cargo_fijo,
                "monto_consumo_extra": consumo_extra,
                "monto_descuentos": descuento,
                "monto_ajustes": ajuste_nc,
                "subtotal": subtotal,
                "monto_igv": igv,
                "monto_total": total,
                "estado_factura": estado,
                "fecha_pago": f_pago.strftime("%Y-%m-%d") if f_pago else "",
                "dias_mora": dias_mora
            })

    df_facturas = pd.DataFrame(facturas_list)
    df_ajustes = pd.DataFrame(ajustes_list)

    # Guardar datasets a CSV
    df_clientes.drop(columns=["id_plan_asignado", "id_ciclo_asignado"]).to_csv(DATA_DIR / "dim_clientes.csv", index=False)
    df_planes.to_csv(DATA_DIR / "dim_planes.csv", index=False)
    df_ciclos.to_csv(DATA_DIR / "dim_ciclos_facturacion.csv", index=False)
    df_facturas.to_csv(DATA_DIR / "fact_facturas_emitidas.csv", index=False)
    df_ajustes.to_csv(DATA_DIR / "fact_ajustes_reclamos.csv", index=False)

    print(f"[OK] Generación finalizada con éxito:")
    print(f"     - Clientes: {len(df_clientes):,}")
    print(f"     - Facturas: {len(df_facturas):,}")
    print(f"     - Ajustes / Reclamos: {len(df_ajustes):,}")

if __name__ == "__main__":
    generar_dataset(num_clientes=3500)
