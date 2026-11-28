"""
Subtema 2.1 - Caso 3: Consultoria de TI que pasa a proveedor de servicios administrados con AIOps.
Codigo del material del profesor (modelos_de_gestion_informatica_2_24.pdf), con el formato reparado
(el PDF parte renglones y desplaza la sangria). La logica no se modifico.
"""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

np.random.seed(42)

def simular_aiops_engine():
    print("=== MOTOR AIOps: PREDICCIÓN DE FALLAS Y GENERACIÓN PREVENTIVA DE TICKETS ===")

    # 1. Simulación de Telemetría de 500 Servidores Industriales
    # Variables: [temperatura_celsius, uso_ram_pct, sectores_reubicados_smart, tasa_errores_lectura]
    n_servidores = 500
    temp = np.random.normal(loc=42, scale=8, size=n_servidores)
    ram = np.random.uniform(low=30, high=95, size=n_servidores)
    sectores_smart = np.random.poisson(lam=1.5, size=n_servidores)
    errores_lectura = np.random.poisson(lam=0.5, size=n_servidores)

    # Probabilidad de falla inminente en 48 horas
    z = -8.0 + 0.1 * temp + 0.05 * ram + 1.2 * sectores_smart + 0.8 * errores_lectura
    prob_falla = 1 / (1 + np.exp(-z))
    fallas_reales = (prob_falla > 0.40).astype(int)

    df_telemetria = pd.DataFrame({
        "temp_celsius": np.round(temp, 1),
        "uso_ram_pct": np.round(ram, 1),
        "sectores_smart": sectores_smart,
        "errores_lectura": errores_lectura,
        "falla_48h": fallas_reales
    })

    X = df_telemetria[["temp_celsius", "uso_ram_pct", "sectores_smart", "errores_lectura"]]
    y = df_telemetria["falla_48h"]

    modelo_aiops = LogisticRegression()
    modelo_aiops.fit(X, y)

    # Simulación de un lote entrante de 5 servidores en tiempo real
    servidores_monitoreados = pd.DataFrame({
        "temp_celsius": [41.2, 58.5, 38.0, 62.1, 44.0],
        "uso_ram_pct": [65.0, 92.0, 45.0, 96.5, 70.0],
        "sectores_smart": [0, 8, 1, 14, 2],
        "errores_lectura": [0, 4, 0, 7, 1]
    }, index=[f"SRV-APODACA-{i}" for i in range(1, 6)])

    probabilidades = modelo_aiops.predict_proba(servidores_monitoreados)[:, 1]

    print("\nEvaluación en Tiempo Real de Servidores Monitoreados:")
    for srv_id, prob in zip(servidores_monitoreados.index, probabilidades):
        accion = "TICKET CRÍTICO PREVENTIVO: Reemplazar disco y liberar memoria" if prob > 0.60 else "OPERACIÓN NORMAL"
        print(f"[{srv_id}] Riesgo de Caída en 48h: {prob*100:.1f}% -> {accion}")

    return modelo_aiops

if __name__ == "__main__":
    simular_aiops_engine()
