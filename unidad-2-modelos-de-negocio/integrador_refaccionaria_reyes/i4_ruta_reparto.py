"""
Integrador (Modulo 2.2 - plataforma / To-Be con IA): planeacion de la ruta de reparto EN BICICLETA
de Refaccionaria Reyes.

El repartidor sale del local (Cerro de la Estrella, Iztapalapa, cerca del Metro Periferico Oriente,
Linea 12) en bicicleta y atiende pedidos locales. Las entregas lejanas las lleva la persona que surte.
El script decide el orden de las paradas para:
  1) llegar a tiempo (cada pedido tiene una hora prometida),
  2) respetar la capacidad de carga de la bicicleta (si no cabe todo, hace dos o mas viajes),
  3) minimizar kilometros (esfuerzo) dentro de lo anterior.
Resuelve el problema exactamente evaluando todas las combinaciones (5! = 120 pedidos en bicicleta, tras excluir los que quedan fuera del radio). Las fechas y horas
las calcula este codigo, no el modelo de lenguaje.

DATOS SIMULADOS: coordenadas, pesos y horas prometidas son ficticios (cercanos a la estacion Periferico
Oriente, 19.3177, -99.0746). Velocidad, capacidad y radio son SUPUESTOS a validar con el repartidor.
Limite conocido: no hay trafico en vivo ni pendientes; con mapas reales (OpenStreetMap con perfil de
bicicleta) se estiman mejor los tiempos, sobre todo en las subidas del Cerro de la Estrella.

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
# nombre, latitud, longitud, peso del pedido (kg), hora prometida de entrega
PEDIDOS = [("Taller 1 (sim.)", 19.3290, -99.0640, 8.0, "10:15"),
           ("Taller 2 (sim.)", 19.3115, -99.0600, 5.0, "10:50"),
           ("Taller 3 (sim.)", 19.3320, -99.0820, 12.0, "10:05"),
           ("Taller 4 (sim.)", 19.3085, -99.0795, 6.0, "11:00"),
           ("Taller 5 (sim.)", 19.3260, -99.0505, 4.0, "12:00"),
           ("Taller 6 (sim.)", 19.3070, -99.0680, 9.0, "10:25")]
ORDEN_ACTUAL = [2, 5, 0, 3, 1, 4]            # orden en que llegaron los pedidos (indices de PEDIDOS)

HORA_SALIDA = "09:30"
FACTOR_URBANO = 1.35                         # las calles no son linea recta
VELOCIDAD_KMH = 13.0                         # bicicleta en ciudad (supuesto)
MIN_POR_PARADA = 5.0
MIN_CARGA = 5.0                              # tiempo de cargar la bicicleta en el local
CAPACIDAD_KG = 20.0                          # carga maxima por viaje (supuesto)
RADIO_BICI_KM = 3.0                          # mas lejos lo entrega quien surta (supuesto)
DIAS_ANIO = 6 * 50                           # 6 dias a la semana, 50 semanas


def a_min(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def a_hhmm(minutos):
    return f"{int(minutos) // 60:02d}:{int(minutos) % 60:02d}"


def haversine_km(a, b):
    r = 6371.0
    f1, f2 = math.radians(a[0]), math.radians(b[0])
    df, dl = f2 - f1, math.radians(b[1] - a[1])
    h = math.sin(df / 2) ** 2 + math.cos(f1) * math.cos(f2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h)) * FACTOR_URBANO


def punto(i):
    return (PEDIDOS[i][1], PEDIDOS[i][2])


def dist(i, j):
    """Distancia en km; el indice -1 es el local."""
    a = (BASE[1], BASE[2]) if i < 0 else punto(i)
    b = (BASE[1], BASE[2]) if j < 0 else punto(j)
    return haversine_km(a, b)


def dividir_en_viajes(orden):
    """Corta la secuencia en viajes segun la capacidad de la bicicleta."""
    viajes, actual, peso = [], [], 0.0
    for i in orden:
        if actual and peso + PEDIDOS[i][3] > CAPACIDAD_KG:
            viajes.append(actual)
            actual, peso = [], 0.0
        actual.append(i)
        peso += PEDIDOS[i][3]
    if actual:
        viajes.append(actual)
    return viajes


def evaluar(nombre, orden):
    viajes = dividir_en_viajes(orden)
    t = a_min(HORA_SALIDA)
    km, tarde_n, tarde_min, detalle = 0.0, 0, 0.0, []
    for v in viajes:
        t += MIN_CARGA
        previo = -1
        for i in v:
            d = dist(previo, i)
            km += d
            t += d / VELOCIDAD_KMH * 60
            retraso = max(0.0, t - a_min(PEDIDOS[i][4]))
            tarde_n += retraso > 0
            tarde_min += retraso
            detalle.append((i, t, retraso))
            t += MIN_POR_PARADA
            previo = i
        d = dist(previo, -1)
        km += d
        t += d / VELOCIDAD_KMH * 60
    return {"nombre": nombre, "viajes": viajes, "km": km, "fin": t, "tarde_n": tarde_n,
            "tarde_min": tarde_min, "detalle": detalle}


def dibujar(actual, optima, ruta="ruta_reparto_optimizada.png"):
    colores = ["#c0392b", "#e67e22", "#8e44ad"]
    colores2 = ["#1f6fb2", "#16a085", "#2c3e50"]
    fig, ejes = plt.subplots(1, 2, figsize=(12.5, 5.8), sharex=True, sharey=True)
    for ax, r, paleta in zip(ejes, (actual, optima), (colores, colores2)):
        for k, viaje in enumerate(r["viajes"]):
            pts = [(BASE[1], BASE[2])] + [punto(i) for i in viaje] + [(BASE[1], BASE[2])]
            ax.plot([p[1] for p in pts], [p[0] for p in pts], "-", color=paleta[k % 3], linewidth=2, label=f"Viaje {k + 1}")
            for n, i in enumerate(viaje, 1):
                ax.scatter(punto(i)[1], punto(i)[0], s=90, color=paleta[k % 3], zorder=3)
                ax.annotate(f"{n}. T{i + 1} ({PEDIDOS[i][4]})", (punto(i)[1], punto(i)[0]), textcoords="offset points", xytext=(6, -12), fontsize=8)
        ax.scatter(BASE[2], BASE[1], s=160, marker="s", color="black", zorder=3)
        ax.annotate("Local", (BASE[2], BASE[1]), textcoords="offset points", xytext=(6, 6))
        ax.set_title(f"{r['nombre']}: {r['km']:.1f} km, {r['tarde_n']} entregas tarde")
        ax.set_xlabel("longitud")
        ax.grid(alpha=0.3)
        ax.legend(loc="upper left", fontsize=8)
    ejes[0].set_ylabel("latitud")
    fig.suptitle("Ruta de reparto en bicicleta: Refaccionaria Reyes (datos simulados)")
    plt.tight_layout()
    plt.savefig(ruta, dpi=150)
    plt.close(fig)
    return ruta


def imprimir(r):
    print(f"{r['nombre']}")
    for k, v in enumerate(r["viajes"], 1):
        kg = sum(PEDIDOS[i][3] for i in v)
        print(f"  Viaje {k} ({kg:.0f} kg): Local -> " + " -> ".join(f"T{i + 1}" for i in v) + " -> Local")
    for i, t, retraso in r["detalle"]:
        marca = "A TIEMPO" if retraso == 0 else f"TARDE {retraso:.0f} min"
        print(f"    T{i + 1}: llega {a_hhmm(t)} (prometido {PEDIDOS[i][4]}) {marca}")
    print(f"  Total: {r['km']:.1f} km | regresa al local a las {a_hhmm(r['fin'])} | entregas tarde: {r['tarde_n']} ({r['tarde_min']:.0f} min en total)\n")


if __name__ == "__main__":
    print("=== PLANEACION DE RUTA DE REPARTO EN BICICLETA: REFACCIONARIA REYES (DATOS SIMULADOS) ===")
    fuera = [i for i in range(len(PEDIDOS)) if dist(-1, i) > RADIO_BICI_KM]
    locales = [i for i in range(len(PEDIDOS)) if i not in fuera]
    print(f"Salida {HORA_SALIDA} | bicicleta {VELOCIDAD_KMH:.0f} km/h | carga maxima {CAPACIDAD_KG:.0f} kg | radio {RADIO_BICI_KM:.0f} km")
    for i in fuera:
        print(f"  ! {PEDIDOS[i][0]} esta a {dist(-1, i):.1f} km (fuera del radio en bici): lo entrega quien surta.")
    print(f"Pedidos en bicicleta: {len(locales)} | Combinaciones evaluadas: {math.factorial(len(locales))}\n")

    orden_actual = [i for i in ORDEN_ACTUAL if i in locales]
    actual = evaluar("Orden de llegada de los pedidos (actual)", orden_actual)
    mejor = min((evaluar("Ruta optimizada", list(o)) for o in itertools.permutations(locales)),
                key=lambda r: (r["tarde_n"], r["tarde_min"], r["km"]))
    imprimir(actual)
    imprimir(mejor)

    ahorro_km = actual["km"] - mejor["km"]
    print(f"AHORRO POR SALIDA: {ahorro_km:.1f} km ({ahorro_km / actual['km']:.0%}) y {actual['tarde_n'] - mejor['tarde_n']} entregas tarde menos")
    print(f"AHORRO ANUAL ({DIAS_ANIO} salidas): {ahorro_km * DIAS_ANIO:,.0f} km de pedaleo evitados")
    if mejor["tarde_n"]:
        peor = max(r for _, _, r in mejor["detalle"])
        print(f"Recomendacion: aun con la mejor ruta hay {mejor['tarde_n']} entrega(s) tarde; salir {peor:.0f} min antes o avisar al taller su hora real.")
    print(f"\nGrafica guardada en: {dibujar(actual, mejor)}")
    print("Fase futura: el agente de IA llama a esta herramienta con los pedidos del dia; el codigo calcula horas y rutas, no el modelo.")
