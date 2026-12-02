"""
Integrador (Modulo 2.1 - formula de rentabilidad y Unit Economics): Refaccionaria Reyes.

Calcula (a) LTV, CAC, ratio LTV/CAC y Payback de un cliente TALLER en el modelo actual (As-Is)
frente al modelo con TI (To-Be), y (b) el retorno de la inversion de la FASE 1 (la minima, con lo
que el negocio ya tiene mas un equipo local de IA sin tarjeta grafica) con tres escenarios. La Fase 2
(sitio web, sensores y luces LED, WhatsApp Business API) se evalua aparte y solo si la Fase 1 funciona.

Principio de diseno: reestructurar con lo que el negocio ya tiene y NO sobreinvertir.

FORMALIZACION: el negocio opera hoy de manera informal (dato por confirmar con el dueno). La Fase 1 NO
incluye costos fiscales: impuestos, contador y facturacion dependen de si se formaliza y de su regimen,
y se evaluan aparte con un contador.

IMPORTANTE: Refaccionaria Reyes no lleva registros de ventas, entradas, egresos ni merma. TODAS las
cifras de abajo son SUPUESTOS DE TRABAJO, para ser reemplazados con cotizaciones y datos reales tras
30-60 dias de captura en el sistema. Lo que SI es real: 3 personas, 6 talleres atendidos y reparto en
bicicleta en una zona acotada de Iztapalapa.

Uso:  python i1_unit_economics_refaccionaria_reyes.py
"""
import pandas as pd

# ---------------- SUPUESTOS (editar con cotizaciones y datos reales) ----------------
# margen bruto 27%; costo de servir = reparto + credito al taller (% de la compra)
TALLER = {
    "As-Is (sin sistema)": {"compra_mensual": 9000.0, "margen": 0.27, "costo_servir": 0.07, "churn_mensual": 0.045, "cac": 6000.0},
    "To-Be (con TI)":      {"compra_mensual": 10500.0, "margen": 0.27, "costo_servir": 0.05, "churn_mensual": 0.030, "cac": 4500.0},
}
INVERSION_FASE1 = {                                   # MXN, una sola vez (COTIZAR cada rubro)
    "Equipo local de IA (PC sin GPU, 8 nucleos, 16 GB de RAM, SSD)": 15000.0,
    "Implementacion: base de datos, catalogo, agentes y carga inicial del inventario": 20000.0,
    "Lector de codigos de barras e impresora de tickets": 4000.0,
    "Capacitacion del personal (3 personas)": 3000.0,
}
COSTO_MENSUAL = {"Internet y energia del equipo": 700.0, "Mantenimiento y soporte": 500.0}
BENEFICIO_BASE = {                                    # MXN por mes (escenario base)
    "Menos merma por compras de baja rotacion": 3000.0,
    "Ventas incrementales por disponibilidad (+8% sobre ~$135k/mes)": 2900.0,
    "Menos tiempo de busqueda en mostrador": 1200.0,
    "Reparto en bici planeado (tiempo del repartidor)": 650.0,
    "Marketing automatizado (tiempo ahorrado, ~3 h/semana)": 650.0,
    "Control de ingresos/egresos y recibos (cierre mas rapido, menos errores)": 800.0,
}
CAPITAL_LIBERADO_UNICO = 35000.0                      # liquidacion del stock muerto al 40% de su costo (ver i2)
FASE2 = {"Sitio web con catalogo y pedidos": 15000.0, "Sensores y luces LED por ubicacion": 22000.0}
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
    sin_capital = inversion / neto if neto > 0 else None
    con_capital = (inversion - unico) / neto if neto > 0 else None
    return {"Beneficio_neto_mensual": round(neto, 0),
            "Payback_sin_capital_liberado": round(sin_capital, 1) if sin_capital else "no se recupera",
            "Payback_con_capital_liberado": round(con_capital, 1) if con_capital else "no se recupera",
            "VAN_36m": round(van, 0), "ROI_36m_%": round((neto * HORIZONTE + unico - inversion) / inversion * 100, 0)}


if __name__ == "__main__":
    print("=== UNIT ECONOMICS DEL CLIENTE TALLER: REFACCIONARIA REYES ===")
    print("(SUPUESTOS DE TRABAJO: el negocio no lleva registros; reemplazar con datos reales)\n")
    print(pd.DataFrame({k: unit_economics(v) for k, v in TALLER.items()}).T.to_string())
    a, b = unit_economics(TALLER["As-Is (sin sistema)"]), unit_economics(TALLER["To-Be (con TI)"])
    print(f"\nEl LTV del taller pasa de ${a['LTV']:,.0f} a ${b['LTV']:,.0f} MXN ({b['LTV'] / a['LTV']:.1f}x) y el ratio LTV/CAC de {a['LTV/CAC']}x a {b['LTV/CAC']}x.")
    print("Lectura: el ratio es alto porque adquirir un taller cuesta poco; el valor del sistema esta en RETENER (churn) y en servir mas barato.")
    print("Con 6 talleres, retener un taller mas por un anio equivale a ~${:,.0f} MXN de contribucion.".format(b["Contribucion_mensual"] * 12))

    inv = sum(INVERSION_FASE1.values())
    ben = sum(BENEFICIO_BASE.values())
    costo = sum(COSTO_MENSUAL.values())
    print("\n=== FASE 1: INVERSION MINIMA (una sola vez; cotizar cada rubro) ===")
    print(pd.Series(INVERSION_FASE1).map("${:,.0f}".format).to_string())
    print(f"TOTAL Fase 1: ${inv:,.0f} MXN")
    print("\nCosto mensual de operacion:")
    print(pd.Series(COSTO_MENSUAL).map("${:,.0f}".format).to_string())
    print(f"TOTAL: ${costo:,.0f} MXN/mes")
    print("Costos fiscales (impuestos, contador, facturacion): NO modelados; dependen de si el negocio se formaliza y de su regimen.")
    print("\nBeneficios mensuales (escenario base):")
    print(pd.Series(BENEFICIO_BASE).map("${:,.0f}".format).to_string())
    print(f"TOTAL beneficios: ${ben:,.0f} MXN/mes")

    print("\n=== RETORNO DE LA FASE 1 (36 meses, tasa 1.5% mensual) ===")
    esc = {"Conservador (60% de los beneficios)": 0.6, "Base (100%)": 1.0, "Optimista (130%)": 1.3}
    tabla = pd.DataFrame({k: evaluar(f, inv, costo, ben, CAPITAL_LIBERADO_UNICO) for k, f in esc.items()}).T
    print(tabla.to_string())
    print("Nota: el payback 'con capital liberado' cuenta la liquidacion unica del stock muerto; el 'sin capital liberado' es el piso prudente.")

    equipo = INVERSION_FASE1["Equipo local de IA (PC sin GPU, 8 nucleos, 16 GB de RAM, SSD)"]
    reuso = evaluar(1.0, inv - equipo, costo, ben, CAPITAL_LIBERADO_UNICO)
    print(f"\nSi el negocio ya tuviera un equipo que cumpla (sin comprar PC): inversion ${inv - equipo:,.0f} | "
          f"payback sin capital liberado {reuso['Payback_sin_capital_liberado']} meses | VAN 36m ${reuso['VAN_36m']:,.0f}")

    f2 = sum(FASE2.values())
    print(f"\n=== FASE 2 (opcional): {', '.join(FASE2)} ===")
    print(f"Inversion ${f2:,.0f} MXN. Recomendacion: aprobar la Fase 1 ya; la Fase 2 solo cuando 3-6 meses de datos reales confirmen el volumen.")
