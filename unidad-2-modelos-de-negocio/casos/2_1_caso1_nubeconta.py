"""
Subtema 2.1 - Caso 1: Diagnostico y reestructuracion de un modelo SaaS B2B (NubeConta MX): unit economics y prediccion de churn.
Codigo del material del profesor (modelos_de_gestion_informatica_2_24.pdf), con el formato reparado
(el PDF parte renglones y desplaza la sangria). La logica no se modifico.
Nota: las cifras que narra el texto del PDF para este caso no coinciden con la salida de este script;
se conserva el codigo del profesor sin cambios y se reporta la discrepancia en el analisis.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

np.random.seed(42)

def calcular_unit_economics(arpu_mensual: float, margen_bruto_pct: float, churn_mensual_pct: float, cac: float) -> dict:
    """
    Calcula los indicadores financieros unitarios fundamentales de un modelo SaaS.
    """
    ltv = (arpu_mensual * margen_bruto_pct) / churn_mensual_pct
    ratio_ltv_cac = ltv / cac
    payback_months = cac / (arpu_mensual * margen_bruto_pct)

    return {
        "LTV_USD": round(ltv, 2),
        "CAC_USD": round(cac, 2),
        "Ratio_LTV_CAC": round(ratio_ltv_cac, 2),
        "Payback_Meses": round(payback_months, 1),

        "Salud_Modelo": "SALUDABLE (>= 3.0x)" if ratio_ltv_cac >= 3.0 else "EN RIESGO CRITICO (< 3.0x)"
    }

def entrenar_predictor_churn():
    print("=== MODELO IA: PREDICCIÓN DE ABANDONO (CHURN) PARA NUBECONTA MX ===")

    # 1. Simulación de datos de 1,000 clientes
    # Variables: [logins_semanales, facturas_emitidas_mes, tickets_soporte_mes, dias_desde_ultimo_login]
    n_clientes = 1000
    logins = np.random.poisson(lam=12, size=n_clientes)
    facturas = np.random.negative_binomial(n=5, p=0.1, size=n_clientes)
    tickets = np.random.poisson(lam=2, size=n_clientes)
    dias_inactivo = np.random.exponential(scale=4, size=n_clientes)

    # Lógica de probabilidad de cancelación empírica
    prob_churn = 1 / (1 + np.exp(-(0.4 * dias_inactivo + 0.3 * tickets - 0.2 * logins - 0.05 * facturas)))
    labels_churn = (prob_churn > 0.55).astype(int)

    df_clientes = pd.DataFrame({
        "logins_semanales": logins,
        "facturas_mes": facturas,
        "tickets_soporte": tickets,
        "dias_inactivo": np.round(dias_inactivo, 1),
        "churn": labels_churn
    })

    X = df_clientes.drop("churn", axis=1)
    y = df_clientes["churn"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)

    modelo = RandomForestClassifier(n_estimators=100, max_depth=5, random_state=42)
    modelo.fit(X_train, y_train)

    y_pred = modelo.predict(X_test)
    print("\nReporte de Rendimiento del Modelo de Detección de Riesgo:")
    print(classification_report(y_test, y_pred, target_names=["Retenido", "En Riesgo de Churn"]))

    # Importancia de características según el algoritmo
    importancias = pd.Series(modelo.feature_importances_, index=X.columns).sort_values(ascending=False)
    print("Variables que más alertan la pérdida de clientes:")
    for var, imp in importancias.items():
        print(f" - {var}: {imp*100:.1f}%")

    return modelo

if __name__ == "__main__":
    # Diagnóstico del modelo antes y después del rediseño
    modelo_antiguo = calcular_unit_economics(arpu_mensual=299/18, margen_bruto_pct=0.40, churn_mensual_pct=0.065, cac=4800/18)

    modelo_nuevo = calcular_unit_economics(arpu_mensual=650/18, margen_bruto_pct=0.75, churn_mensual_pct=0.018, cac=3200/18)

    print("--- DIAGNÓSTICO FINANCIERO DEL MODELO DE NEGOCIO ---")
    print(f"Modelo Antiguo: {modelo_antiguo}")
    print(f"Modelo Nuevo Rediseñado: {modelo_nuevo}\n")

    entrenar_predictor_churn()
