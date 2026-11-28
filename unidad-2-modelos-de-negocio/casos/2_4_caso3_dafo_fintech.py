"""
Subtema 2.4 - Caso 3: DAFO estrategico cruzado con el Canvas en una fintech (sensibilidad ante Banxico).
Codigo del material del profesor (modelos_de_gestion_informatica_2_24.pdf), con el formato reparado
(el PDF parte renglones y desplaza la sangria). La logica no se modifico.
"""
import numpy as np
import pandas as pd

def simular_sensibilidad_tasas_banxico():
    print("=== MODELADO DE SENSIBILIDAD ESTRATÉGICA ANTE TASAS DE BANXICO ===")

    tasas_referencia_pct = [4.5, 7.0, 9.5, 11.25, 13.0]

    monto_cartera_credito_mxn = 150000000.0 # Cartera de $150M MXN

    resultados = []
    for tasa in tasas_referencia_pct:
        # Modelo Antiguo (100% Dependiente de Retail - Fuga masiva cuando Cetes > 8%)
        atractivo_retail = max(0.10, 1.0 - (tasa / 12.0))
        volumen_fondeo_retail = monto_cartera_credito_mxn * atractivo_retail
        tasa_prestamo_desarrollador = tasa + 5.5
        margen_spread_retail = (tasa_prestamo_desarrollador - (tasa + 2.0)) / 100.0
        ingreso_retail = volumen_fondeo_retail * margen_spread_retail

        # Modelo Nuevo Rediseñado (70% Fondeo Institucional + 30% Retail blindado)
        # Los fondos institucionales comprometen capital contractual con Origination Fee del 2.5%
        volumen_institucional = monto_cartera_credito_mxn * 0.70
        volumen_retail_nuevo = monto_cartera_credito_mxn * 0.30 * atractivo_retail

        fee_originacion = volumen_institucional * 0.025
        spread_institucional = volumen_institucional * (2.0 / 100.0) # Spread neto del 2%
        spread_retail_nuevo = volumen_retail_nuevo * (3.5 / 100.0)
        ingreso_nuevo = fee_originacion + spread_institucional + spread_retail_nuevo

        resultados.append({
            "Tasa_Banxico_Pct": f"{tasa:.2f}%",
            "Fondeo_Retail_Antiguo_MXN": f"${volumen_fondeo_retail/1e6:.1f}M",
            "Ingreso_Modelo_Antiguo_MXN": f"${ingreso_retail/1e6:.2f}M",
            "Fondeo_Total_Nuevo_MXN": f"${(volumen_institucional + volumen_retail_nuevo)/1e6:.1f}M",
            "Ingreso_Modelo_Nuevo_MXN": f"${ingreso_nuevo/1e6:.2f}M",
            "Resiliencia": "SOSTENIBLE" if (volumen_institucional + volumen_retail_nuevo) >= (monto_cartera_credito_mxn * 0.8) else "VULNERABLE"
        })

    df_res = pd.DataFrame(resultados)
    print(df_res.to_string(index=False))

if __name__ == "__main__":
    simular_sensibilidad_tasas_banxico()
