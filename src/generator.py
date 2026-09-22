"""Paso 1 del pipeline: genera el dataset sintético en `data/`.

Construye el parque de suscriptores, los planes, los tres ciclos de corte, los
recibos emitidos, los CDR tasados y los reclamos de post-facturación, y los
escribe como CSV. Las reglas de negocio que modela están descritas en
`docs/BUSINESS_LOGIC.md`.

Los descuadres entre lo facturado y los CDR se inyectan de forma controlada:
son el insumo de la página de auditoría del tablero. La semilla es fija
(`random.seed(42)`), así que cualquiera que lo ejecute obtiene exactamente las
mismas cifras que aparecen en el README.

Uso:
    python src/generator.py
"""

import os
import sys
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

OBSERVACIONES_RECLAMO = {
    "SOBREFACTURACION_DATOS": "Descuadre entre consumo facturado y CDRs de datos tasados.",
    "COBRO_NO_RECONOCIDO": "Cliente no reconoce cargo adicional; se contrasta contra CDRs del periodo.",
    "ERROR_TASACION_VOZ": "Diferencia en segundos tasados de voz frente al detalle de llamadas.",
    "PROMOCION_NO_APLICADA": "Promoción vigente del plan no descontada en el ciclo facturado.",
    "ROAMING_NO_RECONOCIDO": "Eventos de roaming sin evidencia de uso en el detalle de CDRs.",
}


def generate_telecom_dataset():
    random.seed(42)
    np.random.seed(42)

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    os.makedirs(data_dir, exist_ok=True)

    print("=" * 70)
    print(">> GENERANDO DATASET ENTERPRISE TELCO (+100,000 REGISTROS CON CDRs)")
    print("=" * 70)

    # 1. Dimensión Ciclos de Facturación
    ciclos = [
        {
            "id_ciclo": 1,
            "codigo_ciclo": "C01",
            "dia_corte": 1,
            "dia_emision": 5,
            "dia_vencimiento": 25,
            "descripcion": "Ciclo 01 - Personas y Residencial Lima Norte / Sur"
        },
        {
            "id_ciclo": 2,
            "codigo_ciclo": "C15",
            "dia_corte": 15,
            "dia_emision": 20,
            "dia_vencimiento": 10,
            "descripcion": "Ciclo 15 - Corporativo, Pyme y Fibra Empresas"
        },
        {
            "id_ciclo": 3,
            "codigo_ciclo": "C28",
            "dia_corte": 28,
            "dia_emision": 2,
            "dia_vencimiento": 22,
            "descripcion": "Ciclo 28 - Clientes Masivos Pospago y Provincias"
        },
    ]
    df_ciclos = pd.DataFrame(ciclos)
    df_ciclos.to_csv(os.path.join(data_dir, "dim_ciclos_facturacion.csv"), index=False, encoding="utf-8")
    print(f"[OK] [1/6] Ciclos de Facturacion generados: {len(df_ciclos)} registros.")

    # 2. Dimensión Planes Comerciales
    planes = [
        {
            "id_plan": 101,
            "codigo_plan": "PLN-POST-39",
            "nombre_plan": "Max Ilimitado 39.90",
            "segmento": "Masivo Pospago",
            "tipo_servicio": "Móvil",
            "cargo_fijo_mensual": 39.90,
            "cuota_datos_gb": 30.0,
            "minutos_voz": "Ilimitado",
            "tarifa_gb_adicional": 15.00,
            "vigente": "S"
        },
        {
            "id_plan": 102,
            "codigo_plan": "PLN-POST-59",
            "nombre_plan": "Max Ilimitado 59.90",
            "segmento": "Masivo Pospago",
            "tipo_servicio": "Móvil",
            "cargo_fijo_mensual": 59.90,
            "cuota_datos_gb": 65.0,
            "minutos_voz": "Ilimitado",
            "tarifa_gb_adicional": 12.00,
            "vigente": "S"
        },
        {
            "id_plan": 103,
            "codigo_plan": "PLN-POST-79",
            "nombre_plan": "Max Ilimitado 79.90",
            "segmento": "Masivo Pospago",
            "tipo_servicio": "Móvil",
            "cargo_fijo_mensual": 79.90,
            "cuota_datos_gb": 105.0,
            "minutos_voz": "Ilimitado",
            "tarifa_gb_adicional": 10.00,
            "vigente": "S"
        },
        {
            "id_plan": 104,
            "codigo_plan": "PLN-POST-109",
            "nombre_plan": "Max Ilimitado 109.90",
            "segmento": "Premium Pospago",
            "tipo_servicio": "Móvil",
            "cargo_fijo_mensual": 109.90,
            "cuota_datos_gb": 160.0,
            "minutos_voz": "Ilimitado",
            "tarifa_gb_adicional": 8.00,
            "vigente": "S"
        },
        {
            "id_plan": 201,
            "codigo_plan": "PLN-FTTH-150",
            "nombre_plan": "Fibra Hogar Simétrica 150Mbps",
            "segmento": "Residencial FTTH",
            "tipo_servicio": "Fijo Internet",
            "cargo_fijo_mensual": 75.00,
            "cuota_datos_gb": 9999.0,
            "minutos_voz": "No Aplica",
            "tarifa_gb_adicional": 0.00,
            "vigente": "S"
        },
        {
            "id_plan": 202,
            "codigo_plan": "PLN-FTTH-300",
            "nombre_plan": "Fibra Hogar Gamer 300Mbps",
            "segmento": "Residencial FTTH",
            "tipo_servicio": "Fijo Internet",
            "cargo_fijo_mensual": 110.00,
            "cuota_datos_gb": 9999.0,
            "minutos_voz": "No Aplica",
            "tarifa_gb_adicional": 0.00,
            "vigente": "S"
        },
        {
            "id_plan": 301,
            "codigo_plan": "PLN-B2B-500",
            "nombre_plan": "Corporativo Pro Conectividad 500Mbps",
            "segmento": "B2B Corporativo",
            "tipo_servicio": "Multi-servicio",
            "cargo_fijo_mensual": 299.00,
            "cuota_datos_gb": 9999.0,
            "minutos_voz": "Ilimitado",
            "tarifa_gb_adicional": 0.00,
            "vigente": "S"
        },
        {
            "id_plan": 302,
            "codigo_plan": "PLN-B2B-TRUNK",
            "nombre_plan": "Cloud Dedicated Trunk B2B",
            "segmento": "B2B Corporativo",
            "tipo_servicio": "Telefonía IP",
            "cargo_fijo_mensual": 550.00,
            "cuota_datos_gb": 9999.0,
            "minutos_voz": "10000 min",
            "tarifa_gb_adicional": 50.00,
            "vigente": "S"
        },
    ]
    df_planes = pd.DataFrame(planes)
    df_planes.to_csv(os.path.join(data_dir, "dim_planes.csv"), index=False, encoding="utf-8")
    print(f"[OK] [2/6] Planes Comerciales generados: {len(df_planes)} registros.")

    # 3. Dimensión Clientes (10,000 suscriptores)
    n_clientes = 10000
    nombres = ["Carlos", "María", "Jorge", "Lucía", "Pedro", "Ana", "Miguel", "Rosa", "David", "Claudia", "Luis", "Elena", "Fernando", "Patricia", "Diego", "Carmen", "Gustavo", "Valeria", "Roberto", "Vanessa"]
    apellidos = ["García", "Rodríguez", "González", "Zapana", "Flores", "Quispe", "Huamán", "Morales", "Vargas", "Castillo", "Reyes", "Gutiérrez", "Chávez", "Mendoza", "Torres", "Pérez", "Sánchez", "Vega", "Ramos", "Espinoza"]
    regiones = ["Lima Centro", "Lima Norte", "Lima Sur", "Callao", "Arequipa", "La Libertad", "Piura", "Cusco", "Junín", "Lambayeque"]
    estados_linea = ["ACTIVO", "ACTIVO", "ACTIVO", "ACTIVO", "SUSPENDIDO", "CANCELADO"]

    clientes = []
    for i in range(1, n_clientes + 1):
        es_empresa = random.random() < 0.08
        if es_empresa:
            nombre = f"Empresa {random.choice(apellidos)} & {random.choice(apellidos)} S.A.C."
            tipo_doc = "RUC"
            num_doc = f"20{random.randint(500000000, 699999999)}"
            segmento = "Corporativo"
            id_ciclo = 2
            plan_id = random.choice([301, 302])
            email = f"contacto@empresa{i}.pe"
            telefono = f"01-{random.randint(2000000, 7999999)}"
        else:
            nombre = f"{random.choice(nombres)} {random.choice(apellidos)} {random.choice(apellidos)}"
            tipo_doc = "DNI"
            num_doc = f"{random.randint(10000000, 79999999)}"
            segmento = "Pyme" if random.random() < 0.15 else "Masivo"
            id_ciclo = random.choice([1, 3])
            plan_id = random.choice([101, 102, 103, 104, 201, 202])
            email = f"cliente{i}@gmail.com"
            telefono = f"9{random.randint(10000000, 99999999)}"

        clientes.append({
            "id_cliente": i,
            "nombre_completo": nombre,
            "tipo_documento": tipo_doc,
            "numero_documento": num_doc,
            "segmento_cliente": segmento,
            "region": random.choice(regiones),
            "correo_electronico": email,
            "telefono_contacto": telefono,
            "id_plan_actual": plan_id,
            "id_ciclo": id_ciclo,
            "score_crediticio": random.randint(300, 950),
            "fecha_alta": (datetime(2022, 1, 1) + timedelta(days=random.randint(0, 1500))).strftime("%Y-%m-%d"),
            "estado_linea": random.choice(estados_linea)
        })
    df_clientes = pd.DataFrame(clientes)
    df_clientes.to_csv(os.path.join(data_dir, "dim_clientes.csv"), index=False, encoding="utf-8")
    print(f"[OK] [3/6] Base de Clientes generada: {len(df_clientes)} suscriptores.")

    # 4. Facturación Masiva y CDRs de Consumo
    periodos = ["2025-09", "2025-10", "2025-11", "2025-12", "2026-01", "2026-02"]
    plan_dict = {p["id_plan"]: p for p in planes}
    
    facturas = []
    ajustes = []
    cdrs = []
    
    id_factura = 1
    id_ajuste = 1
    id_cdr = 1

    tipos_trafico = ["DATOS_NACIONAL", "VOZ_OFFNET", "ROAMING_INTERNACIONAL", "SMS_PREMIUM"]

    for per_idx, periodo in enumerate(periodos):
        year, month = map(int, periodo.split("-"))
        for _, cl in df_clientes.iterrows():
            if cl["estado_linea"] == "CANCELADO" and random.random() < 0.8:
                continue

            plan = plan_dict[cl["id_plan_actual"]]
            cargo_fijo = plan["cargo_fijo_mensual"]
            
            # Consumo adicional regular (18% de las líneas)
            tiene_consumo_extra = random.random() < 0.18
            consumo_extra_tasado = round(random.uniform(5.0, 45.0), 2) if tiene_consumo_extra else 0.00
            
            # Anomalía de sobrefacturación en 1.5% de los casos (falla de tasación rating engine)
            es_anomalia = random.random() < 0.015
            if es_anomalia:
                consumo_extra_facturado = round(consumo_extra_tasado + random.uniform(80.0, 350.0), 2)
            else:
                consumo_extra_facturado = consumo_extra_tasado

            # Generar CDRs de consumo si hubo consumo tasado
            dia_corte_val = 1 if cl["id_ciclo"] == 1 else (15 if cl["id_ciclo"] == 2 else 28)
            fecha_base_cdr = datetime(year, month, min(dia_corte_val, 28)) - timedelta(days=random.randint(1, 25))

            if consumo_extra_tasado > 0:
                n_eventos = random.randint(1, 4)
                monto_restante = consumo_extra_tasado
                for ev_i in range(n_eventos):
                    costo_ev = round(monto_restante / (n_eventos - ev_i), 4) if ev_i < n_eventos - 1 else round(monto_restante, 4)
                    monto_restante -= costo_ev
                    tipo_tr = random.choice(tipos_trafico)
                    vol_mb = round(costo_ev * 120.5, 2) if "DATOS" in tipo_tr else 0.0
                    dur_seg = int(costo_ev * 45) if "VOZ" in tipo_tr else 0
                    
                    cdrs.append({
                        "id_cdr": id_cdr,
                        "id_cliente": cl["id_cliente"],
                        "id_plan": cl["id_plan_actual"],
                        "fecha_hora_evento": (fecha_base_cdr + timedelta(hours=random.randint(1, 20), minutes=random.randint(0, 59))).strftime("%Y-%m-%d %H:%M:%S"),
                        "tipo_trafico": tipo_tr,
                        "volumen_mb": vol_mb,
                        "duracion_segundos": dur_seg,
                        "es_adicional": "S",
                        "costo_tasado": costo_ev,
                        "periodo_facturacion": periodo
                    })
                    id_cdr += 1

            # Descuento promocional vigente en una fracción de los recibos
            descuento = 0.00
            if random.random() < 0.12:
                descuento = round(cargo_fijo * random.choice([0.10, 0.15, 0.20, 0.25]), 2)

            subtotal = round(cargo_fijo + consumo_extra_facturado - descuento, 2)
            igv = round(subtotal * 0.18, 2)
            total = round(subtotal + igv, 2)

            dia_emision = 5 if cl["id_ciclo"] == 1 else (20 if cl["id_ciclo"] == 2 else 2)
            fecha_emision = datetime(year, month, dia_emision)
            fecha_venc = fecha_emision + timedelta(days=20)

            # Estado del pago y morosidad
            prob_pago = 0.88 if cl["score_crediticio"] > 600 else 0.65
            pagado = random.random() < prob_pago
            dias_mora = 0 if pagado else random.randint(5, 95)
            
            if es_anomalia:
                estado_factura = "EN_RECLAMO"
            elif pagado:
                estado_factura = "PAGADA"
            elif dias_mora <= 15:
                estado_factura = "PENDIENTE"
            else:
                estado_factura = "VENCIDA"

            fecha_pago = (fecha_emision + timedelta(days=random.randint(2, 18))).strftime("%Y-%m-%d") if pagado else None
            monto_ajuste_aplicado = 0.00

            # Si hubo anomalía, se genera el reclamo de post-facturación.
            # El dictamen define cuánto se reconoce: solo lo reconocido se
            # aplica como nota de crédito sobre la factura.
            if es_anomalia and random.random() < 0.85:
                monto_reclamo = round((consumo_extra_facturado - consumo_extra_tasado) * 1.18, 2)
                tipo_incidencia = random.choices(
                    [
                        "SOBREFACTURACION_DATOS",
                        "COBRO_NO_RECONOCIDO",
                        "ERROR_TASACION_VOZ",
                        "PROMOCION_NO_APLICADA",
                        "ROAMING_NO_RECONOCIDO",
                    ],
                    weights=[0.42, 0.22, 0.16, 0.12, 0.08],
                    k=1
                )[0]
                estado_reclamo = random.choices(
                    ["PROCEDE", "PROCEDE_PARCIAL", "NO_PROCEDE", "EN_EVALUACION"],
                    weights=[0.58, 0.20, 0.14, 0.08],
                    k=1
                )[0]

                if estado_reclamo == "PROCEDE":
                    monto_reconocido = monto_reclamo
                elif estado_reclamo == "PROCEDE_PARCIAL":
                    monto_reconocido = round(monto_reclamo * random.uniform(0.30, 0.80), 2)
                else:
                    monto_reconocido = 0.00

                monto_ajuste_aplicado = monto_reconocido
                ajustes.append({
                    "id_ajuste": id_ajuste,
                    "numero_reclamo": f"REC-{year}-{id_ajuste:06d}",
                    "id_factura": id_factura,
                    "id_cliente": cl["id_cliente"],
                    "periodo_facturacion": periodo,
                    "fecha_registro": (fecha_emision + timedelta(days=random.randint(3, 10))).strftime("%Y-%m-%d %H:%M:%S"),
                    "tipo_incidencia": tipo_incidencia,
                    "monto_reclamado": monto_reclamo,
                    "monto_reconocido": monto_reconocido,
                    "estado_reclamo": estado_reclamo,
                    "usuario_analista": random.choice(["M. ZAPANA (Lead)", "Y. FLORES", "C. MENESES"]),
                    "observaciones": OBSERVACIONES_RECLAMO[tipo_incidencia]
                })
                id_ajuste += 1

                # Un reclamo aún en evaluación mantiene la factura en disputa;
                # una vez dictaminado, la factura vuelve a su estado de cobranza.
                if estado_reclamo != "EN_EVALUACION":
                    estado_factura = "PAGADA" if pagado else ("PENDIENTE" if dias_mora <= 15 else "VENCIDA")

            facturas.append({
                "id_factura": id_factura,
                "numero_recibo": f"F001-{id_factura:08d}",
                "id_cliente": cl["id_cliente"],
                "id_plan": cl["id_plan_actual"],
                "id_ciclo": cl["id_ciclo"],
                "periodo_facturacion": periodo,
                "fecha_emision": fecha_emision.strftime("%Y-%m-%d"),
                "fecha_vencimiento": fecha_venc.strftime("%Y-%m-%d"),
                "monto_cargo_fijo": cargo_fijo,
                "monto_consumo_extra": consumo_extra_facturado,
                "monto_descuentos": descuento,
                "monto_ajustes": monto_ajuste_aplicado,
                "subtotal": subtotal,
                "monto_igv": igv,
                "monto_total": total,
                "monto_neto_facturado": round(total - monto_ajuste_aplicado, 2),
                "estado_factura": estado_factura,
                "fecha_pago": fecha_pago if fecha_pago else "",
                "dias_mora": dias_mora,
                "es_anomalia_conciliacion": 1 if es_anomalia else 0
            })
            id_factura += 1

    df_facturas = pd.DataFrame(facturas)
    df_facturas.to_csv(os.path.join(data_dir, "fact_facturas_emitidas.csv"), index=False, encoding="utf-8")
    print(f"[OK] [4/6] Facturacion Masiva generada: {len(df_facturas)} facturas.")

    df_ajustes = pd.DataFrame(ajustes)
    df_ajustes.to_csv(os.path.join(data_dir, "fact_ajustes_reclamos.csv"), index=False, encoding="utf-8")
    print(f"[OK] [5/6] Ajustes y Reclamos generados: {len(df_ajustes)} casos de auditoria.")

    df_cdrs = pd.DataFrame(cdrs)
    df_cdrs.to_csv(os.path.join(data_dir, "fact_consumos_cdr.csv"), index=False, encoding="utf-8")
    print(f"[OK] [6/6] Consumos CDRs generados: {len(df_cdrs)} eventos de trafico tasado.")

    print("=" * 70)
    print(f"RESUMEN ENTERPRISE TELCO DATASET:")
    print(f"   - Suscriptores Activos: {len(df_clientes):,}")
    print(f"   - Facturas Totales: {len(df_facturas):,}")
    print(f"   - CDRs de Consumo Tasado: {len(df_cdrs):,}")
    print(f"   - Monto Facturado Total: S/ {df_facturas['monto_total'].sum():,.2f}")
    print(f"   - Ajustes Recuperados/Auditados: S/ {df_ajustes['monto_reconocido'].sum():,.2f}")
    print(f"   - Fugas de Ingreso Detectadas: {df_facturas['es_anomalia_conciliacion'].sum():,} eventos")
    print("=" * 70)

if __name__ == "__main__":
    generate_telecom_dataset()
