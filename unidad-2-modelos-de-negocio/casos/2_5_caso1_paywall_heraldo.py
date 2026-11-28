"""
Subtema 2.5 - Caso 1: Proceso de transformacion editorial: muro de pago dinamico (El Heraldo Metropolitano).
Codigo del material del profesor (modelos_de_gestion_informatica_2_24.pdf), con el formato reparado
(el PDF parte renglones y desplaza la sangria). La logica no se modifico.
"""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

np.random.seed(42)

def entrenar_modelo_paywall_dinamico():
    print("=== MOTOR DE MURO DE PAGO DINÁMICO: EL HERALDO METROPOLITANO ===")

    # 1. Simulación de datos de navegación de 2,000 lectores digitales
    # Variables:
    # - articulos_leidos_mes (volumen de consumo)
    # - dias_visita_mes (frecuencia de hábito)

    # - tiempo_promedio_lectura_min (profundidad de atención)
    # - lecturas_seccion_finanzas (afinidad por contenido de alto valor)
    n_lectores = 2000
    articulos = np.random.negative_binomial(n=3, p=0.2, size=n_lectores)
    dias_visita = np.random.poisson(lam=5, size=n_lectores)
    tiempo_lectura = np.random.normal(loc=2.5, scale=1.2, size=n_lectores)
    finanzas = np.random.poisson(lam=1.2, size=n_lectores)

    # Probabilidad real de pagar suscripción de $99 MXN
    z = -5.0 + (0.25 * articulos) + (0.30 * dias_visita) + (0.45 * tiempo_lectura) + (0.80 * finanzas)
    prob_pago = 1 / (1 + np.exp(-z))
    se_suscribe = (prob_pago > 0.50).astype(int)

    df_lectores = pd.DataFrame({
        "articulos_mes": articulos,
        "dias_visita": np.clip(dias_visita, 1, 30),
        "tiempo_lectura_min": np.clip(tiempo_lectura, 0.5, 15.0),
        "articulos_finanzas": finanzas,
        "se_suscribe": se_suscribe
    })

    X = df_lectores[["articulos_mes", "dias_visita", "tiempo_lectura_min", "articulos_finanzas"]]
    y = df_lectores["se_suscribe"]

    modelo_paywall = LogisticRegression()
    modelo_paywall.fit(X, y)

    # 2. Evaluación en tiempo real de 3 lectores navegando en el portal
    lectores_activos = pd.DataFrame({
        "articulos_mes": [2, 12, 18],
        "dias_visita": [1, 8, 22],
        "tiempo_lectura_min": [0.8, 3.5, 6.2],
        "articulos_finanzas": [0, 2, 8]
    }, index=["Lector_Casual_Facebook", "Lector_Frecuente_Politica", "Lector_Ejecutivo_Financiero"])

    probabilidades = modelo_paywall.predict_proba(lectores_activos)[:, 1]

    print("\nDecisiones del Paywall Dinámico en Tiempo Real:")
    for lector, prob in zip(lectores_activos.index, probabilidades):
        if prob >= 0.70:
            decision = "BLOQUEO HARD PAYWALL: Desplegar oferta anual con descuento corporativo"
        elif prob >= 0.35:
            decision = "BLOQUEO SOFT PAYWALL: Solicitar registro gratuito de correo (Lead Nurturing)"
        else:
            decision = "ACCESO LIBRE: Fomentar consumo sin fricción para construir hábito"

        print(f"[{lector}] Propensión de Pago: {prob*100:.1f}% -> {decision}")

    return modelo_paywall

if __name__ == "__main__":

    entrenar_modelo_paywall_dinamico()
