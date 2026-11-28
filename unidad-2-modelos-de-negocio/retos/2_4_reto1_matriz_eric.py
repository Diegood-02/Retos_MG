"""
Subtema 2.4 - Reto 1: Matriz ERIC y Lienzo Estrategico para una plataforma de logistica
inversa de e-commerce en Mexico (devolucion de mercancia comprada en linea).

El script:
  1) imprime la Matriz ERIC (Eliminar, Reducir, Incrementar, Crear) con 3+ acciones por cuadrante;
  2) calcula el ahorro operativo por devolucion procesada frente a la paqueteria tradicional;
  3) traza el Lienzo Estrategico comparativo y lo guarda como PNG.

Los costos unitarios son SUPUESTOS de simulacion (MXN por devolucion), editables abajo.

Uso:  python 2_4_reto1_matriz_eric.py
"""
import matplotlib
matplotlib.use("Agg")                      # sin ventana: guarda el PNG directamente
import matplotlib.pyplot as plt
import pandas as pd

MATRIZ_ERIC = {
    "ELIMINAR": ["Recoleccion en domicilio con ventana de 8 horas", "Llamadas telefonicas para coordinar la devolucion",
                 "Formularios en papel y guias impresas"],
    "REDUCIR": ["Tiempo de reembolso al cliente (de 10 dias a 48 horas)", "Costo de transporte por ruta consolidada",
                "Merma por producto danado en regreso"],
    "INCREMENTAR": ["Puntos de entrega en tiendas de conveniencia (cobertura)", "Trazabilidad en tiempo real en la app",
                    "Tasa de reventa del producto devuelto"],
    "CREAR": ["Inspeccion de calidad con vision por computadora en el punto de entrega", "Credito inmediato para recompra al devolver",
              "Mercado de reventa certificada (reacondicionado)"],
}

# Costos por devolucion (MXN) - supuestos de simulacion
COSTOS_TRADICIONAL = {"Recoleccion a domicilio": 95.0, "Transporte a centro de distribucion": 60.0,
                      "Inspeccion manual": 35.0, "Reempaque": 20.0, "Atencion al cliente": 40.0,
                      "Merma (12% sobre producto de $450)": 54.0}
COSTOS_PROPUESTA = {"Recoleccion a domicilio": 0.0, "Transporte a centro de distribucion": 40.0,
                    "Inspeccion manual": 18.0, "Reempaque": 12.0, "Atencion al cliente": 10.0,
                    "Merma (5% sobre producto de $450)": 22.5, "Entrega en punto de conveniencia": 45.0}

# Lienzo estrategico: nivel de oferta de 1 (bajo) a 10 (alto) por factor competitivo
LIENZO = {
    "Precio al comercio": (7, 5), "Velocidad de reembolso": (3, 9), "Cobertura de puntos de entrega": (4, 9),
    "Trazabilidad en app": (4, 9), "Atencion telefonica": (8, 3), "Recoleccion a domicilio": (9, 2),
    "Reventa del producto": (2, 8), "Inspeccion automatizada": (1, 8),
}


def ahorro(devoluciones_mes):
    trad, prop = sum(COSTOS_TRADICIONAL.values()), sum(COSTOS_PROPUESTA.values())
    return trad, prop, trad - prop, (trad - prop) / trad, (trad - prop) * devoluciones_mes


def dibujar_lienzo(ruta="lienzo_estrategico_logistica_inversa.png"):
    factores = list(LIENZO)
    trad = [LIENZO[f][0] for f in factores]
    azul = [LIENZO[f][1] for f in factores]
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(factores, trad, marker="o", color="#c0392b", linewidth=2.5, label="Paqueteria tradicional (oceano rojo)")
    ax.plot(factores, azul, marker="s", color="#1f6fb2", linewidth=2.5, label="Propuesta logistica inversa (oceano azul)")
    ax.set_ylim(0, 10.5)
    ax.set_ylabel("Nivel de oferta (1 = bajo, 10 = alto)")
    ax.set_title("Lienzo estrategico: logistica inversa para e-commerce en Mexico")
    ax.grid(axis="y", alpha=0.3)
    plt.xticks(rotation=25, ha="right")
    ax.legend(loc="upper center", ncol=2)
    plt.tight_layout()
    plt.savefig(ruta, dpi=150)
    plt.close(fig)
    return ruta


if __name__ == "__main__":
    print("=== MATRIZ ERIC: LOGISTICA INVERSA PARA E-COMMERCE ===")
    for cuadrante, acciones in MATRIZ_ERIC.items():
        print(f"\n{cuadrante}:")
        for a in acciones:
            print(f"  - {a}")

    trad, prop, ahorro_u, pct, ahorro_mes = ahorro(devoluciones_mes=12000)
    print("\n=== AHORRO OPERATIVO POR DEVOLUCION PROCESADA ===")
    print(pd.DataFrame({"Concepto": list(COSTOS_TRADICIONAL) + ["TOTAL"],
                        "Tradicional_MXN": list(COSTOS_TRADICIONAL.values()) + [trad]}).to_string(index=False))
    print(pd.DataFrame({"Concepto": list(COSTOS_PROPUESTA) + ["TOTAL"],
                        "Propuesta_MXN": list(COSTOS_PROPUESTA.values()) + [prop]}).to_string(index=False))
    print(f"\nCosto tradicional por devolucion: ${trad:,.2f} | Propuesta: ${prop:,.2f}")
    print(f"AHORRO POR DEVOLUCION: ${ahorro_u:,.2f} MXN ({pct:.1%})")
    print(f"Con 12,000 devoluciones al mes: ahorro mensual ${ahorro_mes:,.0f} MXN | anual ${ahorro_mes * 12:,.0f} MXN")
    print(f"\nLienzo estrategico guardado en: {dibujar_lienzo()}")
