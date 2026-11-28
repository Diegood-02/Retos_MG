"""
Subtema 2.3 - Reto 2: Experimento de pretotipado (Smoke Test) para una plataforma de
tutorias academicas con IA entre estudiantes del IPN.

PROTOCOLO DEL EXPERIMENTO
  Hipotesis (H1): al menos 3% de los visitantes unicos comprometeran dinero real.
  Metrica de exito (ILI, Initial Level of Interest): depositos de apartado / visitantes unicos.
  Umbral minimo de viabilidad: ILI = 3%.
  Llamado a la accion (CTA): "Reserva tu lugar en la primera generacion de TutorIA-IPN:
      3 tutorias con IA por solo $49 MXN de apartado (se descuentan de tu primer mes)."
  Moneda de cambio (Skin in the Game): apartado real de $49 MXN (no basta con un 'me interesa').
  Canal: pauta y publicaciones en grupos de estudiantes del IPN (sin construir el producto).
  Regla de decision: prueba binomial unilateral, alfa = 0.05, y cota inferior del IC 95%
      (Wilson) del ILI por encima del umbral.

Uso:  python 2_3_reto2_smoke_test.py
"""
import math
from scipy.stats import binomtest

ILI_UMBRAL = 0.03
ALFA = 0.05
APARTADO_MXN = 49.0
CTA = ("Reserva tu lugar en la primera generacion de TutorIA-IPN: 3 tutorias con IA "
       "por solo $49 MXN de apartado (se descuentan de tu primer mes).")


def wilson(k, n, z=1.96):
    p = k / n
    den = 1 + z ** 2 / n
    centro = (p + z ** 2 / (2 * n)) / den
    margen = z * math.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / den
    return centro - margen, centro + margen


def analizar(nombre, visitantes, clics, registros, depositos, presupuesto_ads):
    ili = depositos / visitantes
    prueba = binomtest(depositos, visitantes, ILI_UMBRAL, alternative="greater")
    bajo, alto = wilson(depositos, visitantes)
    if prueba.pvalue < ALFA and bajo > ILI_UMBRAL:
        veredicto = "HIPOTESIS VALIDADA: construir el MVP"
    elif prueba.pvalue < ALFA:
        veredicto = "SENAL FAVORABLE PERO FRAGIL: ampliar la muestra antes de invertir"
    else:
        veredicto = "HIPOTESIS NO VALIDADA: pivotar la propuesta de valor"
    print(f"--- {nombre} ---")
    print(f"Visitantes: {visitantes:,} | Clics en CTA: {clics:,} ({clics / visitantes:.1%}) | "
          f"Registros: {registros:,} ({registros / visitantes:.1%}) | Apartados pagados: {depositos:,}")
    print(f"ILI observado: {ili:.2%} (umbral {ILI_UMBRAL:.0%}) | IC95% Wilson: [{bajo:.2%}, {alto:.2%}]")
    print(f"Prueba binomial unilateral: p-valor = {prueba.pvalue:.4g} (alfa = {ALFA})")
    if depositos:
        print(f"Costo de adquisicion validado: ${presupuesto_ads / depositos:,.2f} MXN por apartado | "
              f"Ingresos por apartados: ${depositos * APARTADO_MXN:,.0f} MXN")
    print(f"VEREDICTO: {veredicto}\n")


if __name__ == "__main__":
    print("=== SMOKE TEST: TUTORIAS ACADEMICAS CON IA (IPN) ===")
    print(f"CTA: {CTA}")
    print(f"Moneda de cambio: apartado de ${APARTADO_MXN:.0f} MXN | Umbral ILI: {ILI_UMBRAL:.0%}\n")
    analizar("Escenario A (resultado fuerte)", 1800, 310, 160, 90, 2500.0)
    analizar("Escenario B (resultado ambiguo)", 1800, 230, 110, 67, 2500.0)
    analizar("Escenario C (resultado debil)", 1800, 120, 40, 33, 2500.0)
