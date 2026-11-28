"""
Subtema 2.5 - Reto 3: Cuadro de mando de organizacion ambidiestra.

Compara dos lineas de negocio de una empresa de desarrollo de software:
  - Fabrica de software tradicional (EXPLOTACION): se mide con ROI, margen EBITDA, utilizacion.
  - Laboratorio de IA generativa SaaS (EXPLORACION): se debe medir con metricas de aprendizaje
    validado (hipotesis validadas, retencion de pilotos, pista de caja), no con metricas contables.

Genera alertas automaticas cuando el laboratorio es evaluado con metricas contables prematuras
(ROI/EBITDA) mientras es una celula joven: es la trampa que mata la innovacion.

Los datos son SIMULADOS (semilla fija) para ilustrar el modelo.

Uso:  python 2_5_reto3_cuadro_ambidiestra.py
"""
import numpy as np
import pandas as pd

np.random.seed(42)
MESES = 12
EDAD_LAB_MESES = 9               # el laboratorio tiene 9 meses de vida
UMBRAL_MADUREZ_MESES = 24        # antes de 24 meses no debe evaluarse con metricas contables
CAJA_LAB_MXN = 2_400_000


def simular():
    fab_ingresos = np.random.normal(1_800_000, 60_000, MESES)
    fab_costos = fab_ingresos * np.random.normal(0.72, 0.01, MESES)
    lab_ingresos = np.linspace(20_000, 210_000, MESES) + np.random.normal(0, 8_000, MESES)   # MRR creciente
    lab_costos = np.random.normal(430_000, 15_000, MESES)                                  # equipo + GPUs
    return fab_ingresos, fab_costos, lab_ingresos, lab_costos


def construir_cuadro():
    fi, fc, li, lc = simular()
    fab = {"Ingresos_anuales": fi.sum(), "EBITDA": (fi - fc).sum()}
    fab["Margen_EBITDA_%"] = fab["EBITDA"] / fab["Ingresos_anuales"] * 100
    fab["ROI_%"] = fab["EBITDA"] / fc.sum() * 100
    lab = {"Ingresos_anuales": li.sum(), "EBITDA": (li - lc).sum()}
    lab["Margen_EBITDA_%"] = lab["EBITDA"] / lab["Ingresos_anuales"] * 100
    lab["ROI_%"] = lab["EBITDA"] / lc.sum() * 100
    burn = (lc - li)[-3:].mean()
    lab_aprendizaje = {"Experimentos_lanzados": 14, "Hipotesis_validadas": 8,
                       "Tasa_validacion_%": 8 / 14 * 100, "Retencion_pilotos_%": 71.0,
                       "MRR_actual": li[-1], "Burn_mensual": burn,
                       "Pista_de_caja_meses": CAJA_LAB_MXN / burn}
    return fab, lab, lab_aprendizaje


def alertas(esquema_lab, lab, lab_apr):
    msgs = []
    if esquema_lab == "CONTABLE" and EDAD_LAB_MESES < UMBRAL_MADUREZ_MESES and lab["EBITDA"] < 0:
        msgs.append(f"[ALERTA CRITICA] Evaluacion contable PREMATURA: el laboratorio tiene {EDAD_LAB_MESES} meses "
                    f"(< {UMBRAL_MADUREZ_MESES}) y se mide con ROI/EBITDA ({lab['ROI_%']:.0f}% / ${lab['EBITDA']:,.0f}). "
                    "Riesgo de cancelacion injustificada por no cumplir metricas de una unidad madura.")
    if esquema_lab == "CONTABLE" and lab_apr["Tasa_validacion_%"] >= 50 and lab_apr["Pista_de_caja_meses"] >= 6:
        msgs.append(f"[ALERTA] Metricas de aprendizaje favorables (validacion {lab_apr['Tasa_validacion_%']:.0f}%, pista de caja "
                    f"{lab_apr['Pista_de_caja_meses']:.1f} meses) contradicen la lectura contable: se podria matar una apuesta viable.")
    if esquema_lab == "DUAL":
        if lab_apr["Pista_de_caja_meses"] < 6:
            msgs.append(f"[ALERTA] Pista de caja corta ({lab_apr['Pista_de_caja_meses']:.1f} meses): decidir ronda de inversion o pivote.")
        else:
            msgs.append("[OK] El laboratorio se evalua con metricas de aprendizaje y su pista de caja es suficiente.")
    return msgs


if __name__ == "__main__":
    fab, lab, apr = construir_cuadro()
    print("=== CUADRO DE MANDO AMBIDIESTRO: FABRICA DE SOFTWARE vs LABORATORIO DE IA GENERATIVA ===\n")
    tabla = pd.DataFrame({"Fabrica (explotacion)": fab, "Laboratorio IA (exploracion)": lab})
    print("METRICAS CONTABLES (12 meses, MXN):")
    print(tabla.round(1).to_string())
    print("\nMETRICAS DE APRENDIZAJE DEL LABORATORIO:")
    print(pd.Series(apr).round(1).to_string())

    for esquema in ("CONTABLE", "DUAL"):
        print(f"\n--- Esquema de evaluacion aplicado al laboratorio: {esquema} ---")
        for m in alertas(esquema, lab, apr):
            print(m)
    print("\nConclusion: gobernar con METRICAS DUALES (ROI/EBITDA para la fabrica; aprendizaje validado para el laboratorio).")
