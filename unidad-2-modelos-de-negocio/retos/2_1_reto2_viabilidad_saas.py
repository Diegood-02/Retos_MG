"""
Subtema 2.1 - Reto 2: Algoritmo financiero de viabilidad SaaS.

Recibe ARPU mensual, margen de contribucion bruto, churn mensual y presupuesto de
marketing/ventas. Genera una tabla de sensibilidad (LTV, LTV/CAC, Payback) para churn
de 1% a 10% y emite una recomendacion directiva fundamentada.

Nota: el CAC se obtiene como presupuesto de marketing y ventas entre clientes nuevos
del mes, por eso se agrega el parametro --nuevos (clientes nuevos por mes).

Uso:  python 2_1_reto2_viabilidad_saas.py
      python 2_1_reto2_viabilidad_saas.py --arpu 650 --margen 0.75 --churn 0.03 --presupuesto 60000 --nuevos 24
"""
import argparse
import pandas as pd


def metricas(arpu, margen, churn, cac):
    contribucion = arpu * margen                 # utilidad bruta mensual por cliente
    ltv = contribucion / churn                   # valor de vida del cliente
    return {
        "LTV_MXN": round(ltv, 2),
        "LTV/CAC": round(ltv / cac, 2),
        "Payback_meses": round(cac / contribucion, 1),
        "Vida_media_meses": round(1 / churn, 1),
    }


def estatus(ratio, payback):
    if ratio >= 3.0 and payback <= 12:
        return "SALUDABLE"
    if ratio >= 1.5 and payback <= 24:
        return "VIGILAR"
    return "CRITICO"


def tabla_sensibilidad(arpu, margen, cac):
    filas = []
    for pct in range(1, 11):                     # churn de 1% a 10%
        m = metricas(arpu, margen, pct / 100, cac)
        m = {"Churn_mensual": f"{pct}%", **m, "Estatus": estatus(m["LTV/CAC"], m["Payback_meses"])}
        filas.append(m)
    return pd.DataFrame(filas)


def recomendacion(arpu, margen, churn_base, cac):
    m = metricas(arpu, margen, churn_base, cac)
    est = estatus(m["LTV/CAC"], m["Payback_meses"])
    ratio, payback = m["LTV/CAC"], m["Payback_meses"]
    churn_max = (arpu * margen) / (3.0 * cac)    # churn maximo que mantiene LTV/CAC >= 3
    txt = [f"Escenario base (churn {churn_base:.1%}): LTV/CAC = {ratio}x, Payback = {payback} meses -> {est}."]
    txt.append(f"Punto de quiebre: el modelo mantiene LTV/CAC >= 3.0x solo mientras el churn mensual sea <= {churn_max:.2%}.")
    if est == "SALUDABLE":
        colchon = churn_max / churn_base
        txt.append(f"Recomendacion: ESCALAR la inversion en adquisicion; el churn actual tiene un colchon de {colchon:.1f}x antes del punto de quiebre. Vigilar el churn cada mes.")
    elif est == "VIGILAR":
        txt.append("Recomendacion: NO escalar todavia. Primero reducir churn (onboarding, soporte proactivo) o bajar CAC; reevaluar en 90 dias.")
    else:
        txt.append("Recomendacion: DETENER la adquisicion pagada y redisenar el modelo (precio por uso, contratos anuales o reducir CAC) antes de gastar mas.")
    return "\n".join(txt)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Viabilidad SaaS: sensibilidad al churn")
    ap.add_argument("--arpu", type=float, default=650.0, help="ARPU mensual en MXN")
    ap.add_argument("--margen", type=float, default=0.75, help="margen de contribucion bruto (0-1)")
    ap.add_argument("--churn", type=float, default=0.03, help="churn mensual base (0-1)")
    ap.add_argument("--presupuesto", type=float, default=60000.0, help="presupuesto mensual de marketing y ventas MXN")
    ap.add_argument("--nuevos", type=int, default=24, help="clientes nuevos por mes")
    a = ap.parse_args()

    cac = a.presupuesto / a.nuevos
    print("=== VIABILIDAD SAAS: TABLA DE SENSIBILIDAD AL CHURN ===")
    print(f"ARPU: ${a.arpu:,.2f} | Margen: {a.margen:.0%} | Presupuesto M&V: ${a.presupuesto:,.2f} | Clientes nuevos/mes: {a.nuevos}")
    print(f"CAC = ${cac:,.2f} MXN\n")
    print(tabla_sensibilidad(a.arpu, a.margen, cac).to_string(index=False))
    print("\n--- RECOMENDACION DIRECTIVA ---")
    print(recomendacion(a.arpu, a.margen, a.churn, cac))
