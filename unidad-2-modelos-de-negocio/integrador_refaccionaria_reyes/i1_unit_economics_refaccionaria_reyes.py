"""
Integrador (Modulo 2.1 - formula de rentabilidad y Unit Economics): Refaccionaria Reyes.

Calcula (a) LTV, CAC, ratio LTV/CAC y Payback de un cliente TALLER en el modelo actual (As-Is)
frente al modelo con TI (To-Be), y (b) el retorno de la inversion en el proyecto de TI
(base de datos + catalogo digital + sitio web + asistente de busqueda local) con tres escenarios.

IMPORTANTE: Refaccionaria Reyes no lleva registros de ventas, entradas ni merma. TODAS las cifras de
abajo son SUPUESTOS DE TRABAJO, marcados como tales, para ser reemplazados con datos reales tras
30-60 dias de captura en el sistema. Lo que SI es real: 3 personas, 6 talleres atendidos y reparto
en una zona acotada de Iztapalapa.

Uso:  python i1_unit_economics_refaccionaria_reyes.py
"""
import pandas as pd

# ---------------- SUPUESTOS (editar con datos reales) ----------------
# margen bruto 27%; costo de servir = reparto + credito al taller (% de la compra)
TALLER = {
    "As-Is (sin sistema)": {"compra_mensual": 9000.0, "margen": 0.27, "costo_servir": 0.07, "churn_mensual": 0.045, "cac": 6000.0},
    "To-Be (con TI)":      {"compra_mensual": 10500.0, "margen": 0.27, "costo_servir": 0.05, "churn_mensual": 0.030, "cac": 4500.0},
}
INVERSION = {                                         # MXN, una sola vez
    "Base de datos de inventario y catalogo digital": 25000.0,
    "Sitio web con catalogo y pedidos": 15000.0,
    "Equipo (PC/tablet y lector de codigos de barras)": 15000.0,
    "Asistente de busqueda local (IA) - equipo y configuracion": 12000.0,
    "Capacitacion y carga inicial de inventario": 5000.0,
}
COSTO_MENSUAL = 1800.0                                # hosting, internet, soporte
BENEFICIO_BASE = {                                    # MXN por mes (escenario base)
    "Menos merma por compras de baja rotacion": 3000.0,
    "Ventas incrementales por disponibilidad (+8% sobre ~$135k/mes)": 2900.0,
    "Ahorro en ruta de reparto (-18% de km y tiempo)": 1100.0,
    "Menos tiempo de busqueda en mostrador": 1200.0,
}
CAPITAL_LIBERADO_UNICO = 35000.0                      # liquidacion del stock muerto al 40% de su costo (ver i2)
FASE2 = {"inversion": 22000.0, "beneficio_mensual": 1800.0, "nota": "sensores y luces LED por ubicacion"}
TASA_MENSUAL = 0.015                                  # costo de oportunidad ~ 18% anual
HORIZONTE = 36


def unit_economics(d):
    contribucion = d["compra_mensual"] * (d["margen"] - d["costo_servir"])
    ltv = contribucion / d["churn_mensual"]
    return {"Contribucion_mensual": round(contribucion, 0), "LTV": round(ltv, 0), "CAC": d["cac"],
            "LTV/CAC": round(ltv / d["cac"], 1), "Payback_meses": round(d["cac"] / contribucion, 1),
            "Vida_media_meses": round(1 / d["churn_mensual"], 0)}


def evaluar(factor, inversion, costo_mensual, beneficio_mensual, unico=0.0):
    neto = beneficio_mensual * factor - costo_mensual
    flujos = [-inversion + unico] + [neto] * HORIZONTE
    van = sum(f / (1 + TASA_MENSUAL) ** t for t, f in enumerate(flujos))
    payback = (inversion - unico) / neto if neto > 0 else float("inf")
    return {"Beneficio_neto_mensual": round(neto, 0), "Payback_meses": round(payback, 1) if payback != float("inf") else "no se recupera",
            "VAN_36m": round(van, 0), "ROI_36m_%": round((neto * HORIZONTE + unico - inversion) / inversion * 100, 0)}


if __name__ == "__main__":
    print("=== UNIT ECONOMICS DEL CLIENTE TALLER: REFACCIONARIA REYES ===")
    print("(SUPUESTOS DE TRABAJO: el negocio no lleva registros; reemplazar con datos reales)\n")
    print(pd.DataFrame({k: unit_economics(v) for k, v in TALLER.items()}).T.to_string())
    a, b = unit_economics(TALLER["As-Is (sin sistema)"]), unit_economics(TALLER["To-Be (con TI)"])
    print(f"\nEl LTV del taller pasa de ${a['LTV']:,.0f} a ${b['LTV']:,.0f} MXN ({b['LTV'] / a['LTV']:.1f}x) y el ratio LTV/CAC de {a['LTV/CAC']}x a {b['LTV/CAC']}x.")
    print("Lectura: el ratio es alto porque adquirir un taller cuesta poco; el valor del sistema esta en RETENER (churn) y en servir mas barato.")
    print("Con 6 talleres, retener un taller mas por un anio equivale a ~${:,.0f} MXN de contribucion.".format(b["Contribucion_mensual"] * 12))

    inv = sum(INVERSION.values())
    ben = sum(BENEFICIO_BASE.values())
    print("\n=== INVERSION DEL PROYECTO DE TI (una sola vez) ===")
    print(pd.Series(INVERSION).map("${:,.0f}".format).to_string())
    print(f"TOTAL inversion: ${inv:,.0f} MXN | Costo mensual de operacion: ${COSTO_MENSUAL:,.0f} MXN")
    print("\nBeneficios mensuales (escenario base):")
    print(pd.Series(BENEFICIO_BASE).map("${:,.0f}".format).to_string())
    print(f"TOTAL beneficios: ${ben:,.0f} MXN/mes")

    print("\n=== RETORNO DE LA INVERSION (36 meses, tasa 1.5% mensual) ===")
    esc = {"Conservador (60% de los beneficios)": 0.6, "Base (100%)": 1.0, "Optimista (130%)": 1.3}
    tabla = pd.DataFrame({k: evaluar(f, inv, COSTO_MENSUAL, ben, CAPITAL_LIBERADO_UNICO) for k, f in esc.items()}).T
    print(tabla.to_string())

    f2 = evaluar(1.0, FASE2["inversion"], 0.0, FASE2["beneficio_mensual"])
    print(f"\n=== FASE 2 ({FASE2['nota']}) ===")
    print(f"Inversion ${FASE2['inversion']:,.0f} MXN | Beneficio ${FASE2['beneficio_mensual']:,.0f}/mes | Payback {f2['Payback_meses']} meses | VAN 36m ${f2['VAN_36m']:,.0f}")
    print("Recomendacion: aprobar la Fase 1 ya (se paga sola); la Fase 2 solo cuando la captura de datos de 3-6 meses confirme el volumen.")
