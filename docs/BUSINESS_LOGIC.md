# 📡 Lógica de Negocio: Facturación & Revenue Assurance en Telecomunicaciones

Este documento detalla la operativa comercial, tecnológica y regulatoria de los ciclos de facturación masiva y soporte operacional de telecomunicaciones en el Perú (**Claro, Entel, Telefónica**).

---

## 1. Ciclos de Facturación Masiva (*Billing Cycles*)

Para distribuir la carga tecnológica de tasación (*rating engines*) y emisión de comprobantes, el parque de suscriptores se particiona en tres ciclos de corte:

* **Ciclo 01 (C01):**
  - **Día de Corte:** 1 de cada mes.
  - **Periodo Facturado:** Consumos del mes anterior.
  - **Emisión de Recibo:** Día 5.
  - **Fecha de Vencimiento:** Día 25.
  - **Segmento:** Personas y Residencial Lima Norte / Sur.
* **Ciclo 15 (C15):**
  - **Día de Corte:** 15 de cada mes.
  - **Emisión de Recibo:** Día 20.
  - **Fecha de Vencimiento:** Día 10 del mes subsiguiente.
  - **Segmento:** Corporativo, Pyme y Fibra Empresas (B2B).
* **Ciclo 28 (C28):**
  - **Día de Corte:** 28 de cada mes.
  - **Emisión de Recibo:** Día 2 del mes subsiguiente.
  - **Fecha de Vencimiento:** Día 22 del mes subsiguiente.
  - **Segmento:** Clientes Masivos Pospago y Provincias.

---

## 2. Estructura de un Recibo de Telecomunicaciones

El cálculo contable de cada recibo de abonado sigue las normativas tributarias de **SUNAT** (18% IGV) y de protección al usuario de **Osiptel**:

1. **Cargo Fijo Adelantado:** Cobro contractual por la tarifa plana del plan durante el periodo en curso.
2. **Tráfico Adicional Tasado (CDRs):** Consumos excedentes de paquetes de datos, minutos a números especiales o roaming internacional tasados por el motor de red.
3. **Descuentos / Promociones:** Bonificaciones comerciales (portabilidad, descuentos por retención).
4. **Subtotal Gravado:** $\text{Subtotal} = \text{Cargo Fijo} + \text{Consumo Extra} - \text{Descuentos}$.
5. **Impuesto General a las Ventas (IGV 18%):** $\text{IGV} = \text{Subtotal} \times 0.18$.
6. **Monto Total Emitido:** $\text{Total} = \text{Subtotal} + \text{IGV}$.
7. **Notas de Crédito y Ajustes:** Monto compensado ante reclamos fundados por fallas en tasación o indisponibilidad de servicio.

---

## 3. Rol del Especialista de Soporte Operacional & Revenue Assurance

* **Auditoría Pre-Timbrado:** Conciliar el 100% de los CDRs generados contra los montos tasados antes de la emisión oficial.
* **Detección Preventiva de Fugas (*Revenue Leakage*):** Identificar consumos con desviaciones anómalas ($> 2.5\times$ el promedio móvil de 3 periodos) para evitar reclamos ante entes reguladores.
* **SLA de Conciliación:** Garantizar la distribución automatizada de los reportes operativos de cierre a primera hora (08:00 AM) para la jefatura de operaciones.
