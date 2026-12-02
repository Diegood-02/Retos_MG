"""
Integrador (Modulo 2.2 - plataforma / To-Be con IA): planeacion de la ruta de reparto de Refaccionaria Reyes.

El repartidor atiende 6 talleres desde el local (Cerro de la Estrella, Iztapalapa, cerca del Metro
Periferico Oriente, Linea 12). Hoy recorre los pedidos en el orden en que llegan; el script calcula la
ruta optima (el problema del agente viajero resuelto exactamente: 6! = 720 combinaciones) y estima el
ahorro de kilometros, tiempo y combustible.

DATOS SIMULADOS: las coordenadas de los talleres son ficticias (cercanas a la estacion Periferico Oriente,
19.3177, -99.0746) y la ubicacion exacta del local es aproximada. Costo de combustible y rendimiento son
SUPUESTOS no verificados.

Usa solo la libreria estandar y matplotlib.
Uso:  python i4_ruta_reparto.py
Crea: ruta_reparto_optimizada.png (en la carpeta desde donde se ejecuta)
"""
import itertools
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = ("Local Refaccionaria Reyes (aprox.)", 19.3200, -99.0725)
TALLERES = [("Taller 1 (sim.)", 19.3320, -99.0645), ("Taller 2 (sim.)", 19.3100, -99.0575),
            ("Taller 3 (sim.)", 19.3400, -99.0845), ("Taller 4 (sim.)", 19.3050, -99.0825),
            ("Taller 5 (sim.)", 19.3260, -99.0505), ("Taller 6 (sim.)", 19.2980, -99.0685)]
ORDEN_ACTUAL = [2, 5, 0, 3, 1, 4]            # orden en que llegaron los pedidos (indices de TALLERES)

FACTOR_URBANO = 1.35                         # las calles no son linea recta
VELOCIDAD_KMH = 20.0                         # reparto urbano en Iztapalapa (supuesto)
MIN_POR_PARADA = 6.0
KM_POR_LITRO = 10.0                          # supuesto
PRECIO_LITRO = 24.5                          # supuesto no verificado (MXN)
DIAS_ANIO = 6 * 50                           # 6 dias a la semana, 50 semanas


def haversine_km(a, b):
    r = 6371.0
    f1, f2 = math.radians(a[0]), math.radians(b[0])
    df, dl = f2 - f1, math.radians(b[1] - a[1])
    h = math.sin(df / 2) ** 2 + math.cos(f1) * math.cos(f2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h)) * FACTOR_URBANO


def puntos(orden):
    return [(BASE[1], BASE[2])] + [(TALLERES[i][1], TALLERES[i][2]) for i in orden] + [(BASE[1], BASE[2])]


def km_ruta(orden):
    p = puntos(orden)
    return sum(haversine_km(p[i], p[i + 1]) for i in range(len(p) - 1))


def resumen(nombre, orden):
    km = km_ruta(orden)
    minutos = km / VELOCIDAD_KMH * 60 + MIN_POR_PARADA * len(orden)
    costo = km / KM_POR_LITRO * PRECIO_LITRO
    return {"nombre": nombre, "orden": orden, "km": km, "min": minutos, "costo": costo}


def dibujar(actual, optima, ruta="ruta_reparto_optimizada.png"):
    fig, ejes = plt.subplots(1, 2, figsize=(12, 5.5), sharex=True, sharey=True)
    for ax, r, color in zip(ejes, (actual, optima), ("#c0392b", "#1f6fb2")):
        p = puntos(r["orden"])
        ax.plot([x[1] for x in p], [x[0] for x in p], "-", color=color, linewidth=2)
        ax.scatter(BASE[2], BASE[1], s=160, marker="s", color="black", zorder=3)
        ax.annotate("Local", (BASE[2], BASE[1]), textcoords="offset points", xytext=(6, 6))
        for k, i in enumerate(r["orden"], 1):
            ax.scatter(TALLERES[i][2], TALLERES[i][1], s=90, color=color, zorder=3)
            ax.annotate(f"{k}. T{i + 1}", (TALLERES[i][2], TALLERES[i][1]), textcoords="offset points", xytext=(6, -12))
        ax.set_title(f"{r['nombre']}: {r['km']:.1f} km, {r['min']:.0f} min")
        ax.set_xlabel("longitud")
        ax.grid(alpha=0.3)
    ejes[0].set_ylabel("latitud")
    fig.suptitle("Ruta de reparto: Refaccionaria Reyes (datos simulados)")
    plt.tight_layout()
    plt.savefig(ruta, dpi=150)
    plt.close(fig)
    return ruta


if __name__ == "__main__":
    print("=== PLANEACION DE RUTA DE REPARTO: REFACCIONARIA REYES (DATOS SIMULADOS) ===")
    print(f"Base: {BASE[0]} | Talleres: {len(TALLERES)} | Combinaciones evaluadas: {math.factorial(len(TALLERES))}\n")
    actual = resumen("Orden de llegada (actual)", ORDEN_ACTUAL)
    mejor = min((resumen("Ruta optimizada", list(o)) for o in itertools.permutations(range(len(TALLERES)))), key=lambda r: r["km"])
    for r in (actual, mejor):
        print(f"{r['nombre']}: " + " -> ".join(["Local"] + [f"T{i + 1}" for i in r["orden"]] + ["Local"]))
        print(f"    {r['km']:.1f} km | {r['min']:.0f} min | combustible ${r['costo']:.2f} MXN\n")
    ahorro_km = actual["km"] - mejor["km"]
    print(f"AHORRO POR SALIDA: {ahorro_km:.1f} km ({ahorro_km / actual['km']:.0%}) | {actual['min'] - mejor['min']:.0f} min | ${actual['costo'] - mejor['costo']:.2f} MXN")
    print(f"AHORRO ANUAL ({DIAS_ANIO} salidas): {ahorro_km * DIAS_ANIO:,.0f} km | {(actual['min'] - mejor['min']) * DIAS_ANIO / 60:,.0f} horas | ${(actual['costo'] - mejor['costo']) * DIAS_ANIO:,.0f} MXN")
    print(f"\nGrafica guardada en: {dibujar(actual, mejor)}")
    print("Fase futura: la IA recalcula la ruta en vivo con los pedidos del dia, ventanas de entrega y trafico.")
