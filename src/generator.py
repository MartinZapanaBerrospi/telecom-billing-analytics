import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def generate_telecom_dataset():
    random.seed(42)
    np.random.seed(42)

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    os.makedirs(data_dir, exist_ok=True)

    print("=" * 60)
    print("🚀 GENERANDO DATASET ENTERPRISE TELCO (+100,000 REGISTROS)")
    print("=" * 60)

    # 1. Dimensión Ciclos de Facturación
    ciclos = [
        {"id_ciclo": 1, "codigo_ciclo": "C01", "dia_corte": 1, "dia_emision": 5, "dia_vencimiento": 25, "descripcion": "Ciclo 01 - Personas y Residencial Lima Norte / Sur"},
        {"id_ciclo": 2, "codigo_ciclo": "C15", "dia_corte": 15, "dia_emision": 20, "dia_vencimiento": 10, "descripcion": "Ciclo 15 - Corporativo, Pyme y Fibra Empresas"},
        {"id_ciclo": 3, "codigo_ciclo": "C28", "dia_corte": 28, "dia_emision": 2, "dia_vencimiento": 22, "descripcion": "Ciclo 28 - Clientes Masivos Pospago y Provincias"},
    ]
    df_ciclos = pd.DataFrame(ciclos)
    df_ciclos.to_csv(os.path.join(data_dir, "dim_ciclos_facturacion.csv"), index=False, encoding="utf-8")
    print(f"✔ [1/5] Ciclos de Facturación generados: {len(df_ciclos)} registros.")

    # 2. Dimensión Planes Comerciales
    planes = [
        {"id_plan": 101, "nombre_plan": "Max Ilimitado 39.90", "segmento": "Masivo Pospago", "tipo_servicio": "Móvil", "cargo_fijo": 39.90, "datos_gb": 30, "minutos": "Ilimitado", "tarifa_mb_adicional": 0.015},
        {"id_plan": 102, "nombre_plan": "Max Ilimitado 59.90", "segmento": "Masivo Pospago", "tipo_servicio": "Móvil", "cargo_fijo": 59.90, "datos_gb": 65, "minutos": "Ilimitado", "tarifa_mb_adicional": 0.012},
        {"id_plan": 103, "nombre_plan": "Max Ilimitado 79.90", "segmento": "Masivo Pospago", "tipo_servicio": "Móvil", "cargo_fijo": 79.90, "datos_gb": 105, "minutos": "Ilimitado", "tarifa_mb_adicional": 0.010},
        {"id_plan": 104, "nombre_plan": "Max Ilimitado 109.90", "segmento": "Premium Pospago", "tipo_servicio": "Móvil", "cargo_fijo": 109.90, "datos_gb": 160, "minutos": "Ilimitado", "tarifa_mb_adicional": 0.008},
        {"id_plan": 201, "nombre_plan": "Fibra Hogar Simétrica 150Mbps", "segmento": "Residencial FTTH", "tipo_servicio": "Fijo Internet", "cargo_fijo": 75.00, "datos_gb": 9999, "minutos": "N/A", "tarifa_mb_adicional": 0.000},
        {"id_plan": 202, "nombre_plan": "Fibra Hogar Gamer 300Mbps", "segmento": "Residencial FTTH", "tipo_servicio": "Fijo Internet", "cargo_fijo": 110.00, "datos_gb": 9999, "minutos": "N/A", "tarifa_mb_adicional": 0.000},
        {"id_plan": 301, "nombre_plan": "Corporativo Pro Conectividad 500Mbps", "segmento": "B2B Corporativo", "tipo_servicio": "Multi-servicio", "cargo_fijo": 299.00, "datos_gb": 9999, "minutos": "Ilimitado", "tarifa_mb_adicional": 0.000},
        {"id_plan": 302, "nombre_plan": "Cloud Dedicated Trunk B2B", "segmento": "B2B Corporativo", "tipo_servicio": "Telefonía IP", "cargo_fijo": 550.00, "datos_gb": 9999, "minutos": "10000 min", "tarifa_mb_adicional": 0.050},
    ]
    df_planes = pd.DataFrame(planes)
    df_planes.to_csv(os.path.join(data_dir, "dim_planes.csv"), index=False, encoding="utf-8")
    print(f"✔ [2/5] Planes Comerciales generados: {len(df_planes)} registros.")

    # 3. Dimensión Clientes (10,000 suscriptores)
    n_clientes = 10000
    nombres = ["Carlos", "María", "Jorge", "Lucía", "Pedro", "Ana", "Miguel", "Rosa", "David", "Claudia", "Luis", "Elena", "Fernando", "Patricia", "Diego", "Carmen", "Gustavo", "Valeria", "Roberto", "Vanessa"]
    apellidos = ["García", "Rodríguez", "González", "Zapana", "Flores", "Quispe", "Huamán", "Morales", "Vargas", "Castillo", "Reyes", "Gutiérrez", "Chávez", "Mendoza", "Torres", "Pérez", "Sánchez", "Vega", "Ramos", "Espinoza"]
    departamentos = ["Lima", "Callao", "Arequipa", "La Libertad", "Piura", "Cusco", "Junín", "Lambayeque", "Áncash", "Ica"]
    estados_cliente = ["ACTIVO", "ACTIVO", "ACTIVO", "ACTIVO", "SUSPENDIDO_PARCIAL", "SUSPENDIDO_TOTAL", "BLOQUEADO_MOROSO"]

    clientes = []
    for i in range(1, n_clientes + 1):
        nombre = f"{random.choice(nombres)} {random.choice(apellidos)} {random.choice(apellidos)}"
        es_empresa = random.random() < 0.08
        if es_empresa:
            nombre = f"Empresa {random.choice(apellidos)} & Asociados S.A.C."
            tipo_doc = "RUC"
            num_doc = f"20{random.randint(500000000, 699999999)}"
            id_ciclo = 2
            plan_id = random.choice([301, 302])
        else:
            tipo_doc = "DNI"
            num_doc = f"{random.randint(10000000, 79999999)}"
            id_ciclo = random.choice([1, 3])
            plan_id = random.choice([101, 102, 103, 104, 201, 202])

        clientes.append({
            "id_cliente": i,
            "tipo_documento": tipo_doc,
            "numero_documento": num_doc,
            "nombre_completo": nombre,
            "departamento": random.choice(departamentos),
            "id_plan_actual": plan_id,
            "id_ciclo": id_ciclo,
            "estado_cliente": random.choice(estados_cliente),
            "score_crediticio_telco": random.randint(300, 950),
            "fecha_alta": (datetime(2022, 1, 1) + timedelta(days=random.randint(0, 1500))).strftime("%Y-%m-%d")
        })
    df_clientes = pd.DataFrame(clientes)
    df_clientes.to_csv(os.path.join(data_dir, "dim_clientes.csv"), index=False, encoding="utf-8")
    print(f"✔ [3/5] Base de Clientes generada: {len(df_clientes)} suscriptores.")

    # 4. Facturación Masiva (50,000+ Facturas a lo largo de 6 periodos)
    periodos = ["2025-09", "2025-10", "2025-11", "2025-12", "2026-01", "2026-02"]
    plan_dict = {p["id_plan"]: p for p in planes}
    
    facturas = []
    ajustes = []
    id_factura = 1
    id_ajuste = 1

    for per_idx, periodo in enumerate(periodos):
        year, month = map(int, periodo.split("-"))
        for _, cl in df_clientes.iterrows():
            # Factor de churn/suspensión
            if cl["estado_cliente"] == "BLOQUEADO_MOROSO" and random.random() < 0.4:
                continue

            plan = plan_dict[cl["id_plan_actual"]]
            cargo_fijo = plan["cargo_fijo"]
            
            # Simulamos consumo adicional y cargos roaming/SVAs
            tiene_consumo_extra = random.random() < 0.18
            consumo_extra = round(random.uniform(5.0, 45.0), 2) if tiene_consumo_extra else 0.00
            
            # Anomalía de sobrefacturación en 1.5% de los casos (falla de tasación CDR)
            es_anomalia = random.random() < 0.015
            if es_anomalia:
                consumo_extra = round(consumo_extra + random.uniform(80.0, 350.0), 2)

            subtotal = cargo_fijo + consumo_extra
            igv = round(subtotal * 0.18, 2)
            total = round(subtotal + igv, 2)

            dia_emision = 5 if cl["id_ciclo"] == 1 else (20 if cl["id_ciclo"] == 2 else 2)
            fecha_emision = datetime(year, month, dia_emision)
            dia_venc = 25 if cl["id_ciclo"] == 1 else (10 if cl["id_ciclo"] == 2 else 22)
            fecha_venc = fecha_emision + timedelta(days=20)

            # Estado del pago
            prob_pago = 0.88 if cl["score_crediticio_telco"] > 600 else 0.65
            pagado = random.random() < prob_pago
            dias_mora = 0 if pagado else random.randint(5, 95)
            estado_pago = "PAGADO" if pagado else ("PENDIENTE" if dias_mora <= 15 else "VENCIDO_MOROSO")

            monto_ajuste_aplicado = 0.00

            # Si hubo anomalía, cliente presenta reclamo y se aplica Nota de Crédito
            if es_anomalia and random.random() < 0.85:
                monto_reclamo = round(consumo_extra * random.uniform(0.70, 1.0), 2)
                monto_ajuste_aplicado = monto_reclamo
                ajustes.append({
                    "id_ajuste": id_ajuste,
                    "id_factura": id_factura,
                    "id_cliente": cl["id_cliente"],
                    "periodo_facturacion": periodo,
                    "tipo_ajuste": "NOTA_CREDITO_SOBREFACTURACION",
                    "motivo_reclamo": "Error en tasación de CDRs datos excedentes",
                    "monto_solicitado": monto_reclamo,
                    "monto_aprobado": monto_reclamo,
                    "estado_aprobacion": "APROBADO_SOPORTE_OPERACIONAL",
                    "analista_aprobador": random.choice(["M. ZAPANA (Lead)", "Y. FLORES", "C. MENESES"]),
                    "fecha_registro": (fecha_emision + timedelta(days=random.randint(3, 10))).strftime("%Y-%m-%d %H:%M:%S")
                })
                id_ajuste += 1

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
                "monto_consumo_extra": consumo_extra,
                "monto_subtotal": subtotal,
                "monto_igv": igv,
                "monto_total": total,
                "monto_ajustes": monto_ajuste_aplicado,
                "monto_neto_facturado": round(total - monto_ajuste_aplicado, 2),
                "estado_pago": estado_pago,
                "dias_mora": dias_mora,
                "es_anomalia_conciliacion": 1 if es_anomalia else 0
            })
            id_factura += 1

    df_facturas = pd.DataFrame(facturas)
    df_facturas.to_csv(os.path.join(data_dir, "fact_facturas_emitidas.csv"), index=False, encoding="utf-8")
    print(f"✔ [4/5] Facturación Masiva generada: {len(df_facturas)} facturas.")

    df_ajustes = pd.DataFrame(ajustes)
    df_ajustes.to_csv(os.path.join(data_dir, "fact_ajustes_reclamos.csv"), index=False, encoding="utf-8")
    print(f"✔ [5/5] Ajustes y Reclamos generados: {len(df_ajustes)} casos de auditoría.")

    print("=" * 60)
    print(f"🎯 RESUMEN ENTERPRISE TELCO DATASET:")
    print(f"   - Suscriptores Activos: {len(df_clientes):,}")
    print(f"   - Facturas Totales: {len(df_facturas):,}")
    print(f"   - Monto Facturado Total: S/ {df_facturas['monto_total'].sum():,.2f}")
    print(f"   - Ajustes Recuperados/Auditados: S/ {df_ajustes['monto_aprobado'].sum():,.2f}")
    print(f"   - Fugas de Ingreso Detectadas: {df_facturas['es_anomalia_conciliacion'].sum():,} eventos")
    print("=" * 60)

if __name__ == "__main__":
    generate_telecom_dataset()
