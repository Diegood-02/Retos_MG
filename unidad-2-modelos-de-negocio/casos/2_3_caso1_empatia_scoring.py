"""
Subtema 2.3 - Caso 1: Mapa de empatia y Jobs-to-be-Done: scoring alternativo de microcredito.
Codigo del material del profesor (modelos_de_gestion_informatica_2_24.pdf), con el formato reparado
(el PDF parte renglones y desplaza la sangria). La logica no se modifico.
"""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

np.random.seed(42)

def calcular_score_alternativo_ia():
    print("=== MOTOR DE SCORING ALTERNATIVO: CUNAH FINANZAS ===")

    # 1. Simulación de datos de 1,000 trabajadoras del hogar no bancarizadas
    # Variables no tradicionales:
    # - meses_antiguedad_linea_celular (estabilidad de identidad)
    # - recargas_telefonicas_puntuales_mes (consistencia de liquidez)
    # - porcentaje_cumplimiento_tanda (reputación social)
    # - retiros_efectivo_semana (patrón de gasto)
    n_muestras = 1000
    antiguedad_celular = np.random.normal(loc=36, scale=12, size=n_muestras)
    recargas_puntuales = np.random.poisson(lam=4, size=n_muestras)
    cumplimiento_tanda = np.random.beta(a=8, b=1.5, size=n_muestras) # Alta moral de pago comunitaria
    retiros_semana = np.random.poisson(lam=2, size=n_muestras)

    # Fórmula empírica de probabilidad de pago de microcrédito
    z = -3.5 + (0.04 * antiguedad_celular) + (0.35 * recargas_puntuales) + (3.0 * cumplimiento_tanda) - (0.2 * retiros_semana)
    prob_pago = 1 / (1 + np.exp(-z))
    pago_puntual = (prob_pago > 0.65).astype(int)

    df_entrenamiento = pd.DataFrame({
        "antiguedad_celular": np.clip(antiguedad_celular, 6, 72),
        "recargas_puntuales": recargas_puntuales,
        "cumplimiento_tanda": np.round(cumplimiento_tanda, 2),
        "retiros_semana": retiros_semana,
        "pago_puntual": pago_puntual
    })

    X = df_entrenamiento[["antiguedad_celular", "recargas_puntuales", "cumplimiento_tanda", "retiros_semana"]]
    y = df_entrenamiento["pago_puntual"]

    modelo_score = LogisticRegression()
    modelo_score.fit(X, y)

    # Evaluación de 3 perfiles de solicitantes en tiempo real
    solicitantes = pd.DataFrame({

        "antiguedad_celular": [48.0, 12.0, 60.0],
        "recargas_puntuales": [4, 1, 6],
        "cumplimiento_tanda": [0.95, 0.40, 1.00],
        "retiros_semana": [1, 5, 2]
    }, index=["Sra. Maria_Puebla", "Joven_Ana_Nezahualcoyotl", "Sra. Carmen_Iztapalapa"])

    probabilidades = modelo_score.predict_proba(solicitantes)[:, 1]

    print("\nEvaluación en Tiempo Real de Microcrédito Alternativo:")
    for nombre, prob in zip(solicitantes.index, probabilidades):
        score_puntos = int(prob * 850) # Escala tipo FICO/Buró de 300 a 850
        decision = "CRÉDITO AUTORIZADO ($3,500 MXN)" if score_puntos >= 650 else "CRÉDITO EN CAPACITACIÓN PREVENTIVA"
        print(f"[{nombre}] Score Alternativo: {score_puntos} pts (Prob: {prob*100:.1f}%) -> {decision}")

    return modelo_score

if __name__ == "__main__":
    calcular_score_alternativo_ia()
