"""
Subtema 2.2 - Reto 2: Viabilidad de una plataforma multilateral (creadores educativos
y estudiantes universitarios).

Simula efectos de red cruzados (mas creadores -> mas estudiantes -> mas creadores) con
funciones de elasticidad, y calcula el Take Rate optimo que maximiza el ingreso de la
plataforma sin que los creadores abandonen la red (retencion minima de creadores).

Modelo (todos los parametros son supuestos de simulacion, editables arriba):
  - Retencion de creadores: ((1 - t) / (1 - t0)) ** eps_creadores   (elasticidad de oferta)
  - Precio al estudiante:   p0 * (1 + traslado * (t - t0) / (1 - t0))  (traslado de la comision)
  - Demanda estudiantil:    (P / p0) ** (-eps_estudiantes)           (elasticidad precio)
  - Efectos cruzados:       C = C0*R*(S/S0)**gamma ;  S = S0*dem*(C/C0)**beta  (punto fijo)
  - Ingreso plataforma/mes: t * P * compras_por_estudiante * S

Uso:  python 2_2_reto2_plataforma_multilateral.py
"""
import pandas as pd

# ---- Parametros de simulacion ----
C0, S0 = 120, 4000            # creadores y estudiantes en la linea base
T0 = 0.15                     # take rate de referencia
P0 = 350.0                    # precio promedio de un curso (MXN)
COMPRAS = 0.8                 # compras por estudiante al mes
EPS_CREADORES = 2.0           # elasticidad de oferta de creadores respecto a su parte neta
EPS_ESTUDIANTES = 1.2         # elasticidad precio de la demanda estudiantil
TRASLADO = 0.5                # fraccion de la comision que se traslada al precio del estudiante
BETA = 0.5                    # efecto de red: creadores -> estudiantes
GAMMA = 0.25                  # efecto de red: estudiantes -> creadores
RETENCION_MIN = 0.70          # los creadores no deben caer por debajo de 70% de la linea base


def simular(t):
    retencion = ((1 - t) / (1 - T0)) ** EPS_CREADORES
    precio = P0 * (1 + TRASLADO * (t - T0) / (1 - T0))
    demanda_precio = (precio / P0) ** (-EPS_ESTUDIANTES)
    C, S = float(C0), float(S0)
    for _ in range(200):                           # iteracion de punto fijo
        C_nuevo = C0 * retencion * (S / S0) ** GAMMA
        S_nuevo = S0 * demanda_precio * (C_nuevo / C0) ** BETA
        if abs(C_nuevo - C) < 1e-9 and abs(S_nuevo - S) < 1e-9:
            C, S = C_nuevo, S_nuevo
            break
        C, S = C_nuevo, S_nuevo
    ingreso = t * precio * COMPRAS * S
    return {"take_rate": t, "creadores": C, "estudiantes": S, "precio_estudiante": precio,
            "retencion_creadores": C / C0, "ingreso_plataforma_mes": ingreso}


if __name__ == "__main__":
    print("=== PLATAFORMA MULTILATERAL: TAKE RATE OPTIMO (creadores educativos <-> estudiantes) ===")
    filas = [simular(round(t / 100, 2)) for t in range(5, 56)]
    df = pd.DataFrame(filas)
    df["factible"] = df["retencion_creadores"] >= RETENCION_MIN

    optimo_libre = df.loc[df["ingreso_plataforma_mes"].idxmax()]
    optimo = df[df["factible"]].loc[df[df["factible"]]["ingreso_plataforma_mes"].idxmax()]

    muestra = df[df["take_rate"].isin([0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50])].copy()
    muestra["take_rate"] = muestra["take_rate"].map("{:.0%}".format)
    muestra["creadores"] = muestra["creadores"].round(1)
    muestra["estudiantes"] = muestra["estudiantes"].round(0).astype(int)
    muestra["precio_estudiante"] = muestra["precio_estudiante"].round(2)
    muestra["retencion_creadores"] = muestra["retencion_creadores"].map("{:.1%}".format)
    muestra["ingreso_plataforma_mes"] = muestra["ingreso_plataforma_mes"].map("${:,.0f}".format)
    muestra["factible"] = muestra["factible"].map({True: "SI", False: "NO (se van creadores)"})
    print(muestra.to_string(index=False))

    print(f"\nOptimo SIN restriccion: take rate {optimo_libre['take_rate']:.0%} -> "
          f"ingreso ${optimo_libre['ingreso_plataforma_mes']:,.0f}/mes, retencion de creadores {optimo_libre['retencion_creadores']:.1%}")
    print(f"Optimo CON restriccion (retencion >= {RETENCION_MIN:.0%}): TAKE RATE = {optimo['take_rate']:.0%} -> "
          f"ingreso ${optimo['ingreso_plataforma_mes']:,.0f}/mes, retencion de creadores {optimo['retencion_creadores']:.1%}, "
          f"{optimo['creadores']:.0f} creadores y {optimo['estudiantes']:.0f} estudiantes")
