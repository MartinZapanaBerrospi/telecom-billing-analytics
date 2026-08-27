# 🏛️ Guía del Modelo Dimensional (Esquema en Estrella)
### Arquitectura de Datos para Reporting en Telecomunicaciones

```
                      +-------------------+
                      |   dim_clientes    |
                      +-------------------+
                      | PK: id_cliente    |
                      +---------+---------+
                                | 1
                                |
                                | *
                      +---------+---------+
+-------------------+ |                   | * +-------------------+
|    dim_planes     | |   fact_facturas   +---+  fact_ajustes     |
+-------------------+ |     _emitidas     |   |    _reclamos      |
| PK: id_plan       +-+                   |   +-------------------+
+-------------------+ *         +         |   | PK: id_ajuste     |
                                |         |   | FK: id_factura    |
                      +---------+---------+   +-------------------+
                      | FK: id_ciclo      |
                      +---------+---------+
                                | *
                                |
                                | 1
                      +---------+---------+
                      |   dim_ciclos_     |
                      |   facturacion     |
                      +-------------------+
                      | PK: id_ciclo      |
                      +-------------------+
```

### Relaciones y Cardinalidades
1. **`dim_clientes` [1] -> [N] `fact_facturas_emitidas`**: Relación por `id_cliente`.
2. **`dim_planes` [1] -> [N] `fact_facturas_emitidas`**: Relación por `id_plan`.
3. **`dim_ciclos_facturacion` [1] -> [N] `fact_facturas_emitidas`**: Relación por `id_ciclo`.
4. **`fact_facturas_emitidas` [1] -> [N] `fact_ajustes_reclamos`**: Relación por `id_factura`.
