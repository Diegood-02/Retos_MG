"""
Integrador (Modulo 2.1 - estado deseado / To-Be): base de datos de inventario de Refaccionaria Reyes.

Refaccionaria Reyes (refaccionaria en Cerro de la Estrella, Iztapalapa) hoy NO registra entradas,
salidas, ventas ni merma. Este script crea el esquema SQLite que reemplazaria esa falta de control
y lo llena con DATOS SIMULADOS (semilla fija) para demostrar los analisis posteriores.

TODOS LOS DATOS SON SIMULADOS. Cuando el negocio empiece a capturar sus ventas reales,
estas tablas se cargan con datos reales y el resto de los scripts funciona igual.

Uso:  python i0_base_datos_inventario.py
Crea: refaccionaria_reyes.db (en esta carpeta)
"""
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

DB = Path(__file__).parent / "refaccionaria_reyes.db"
FECHA_CORTE = pd.Timestamp("2026-11-27")           # fecha de corte para antiguedad de ventas
SEMILLA = 42

CATALOGO = {
    "Frenos": ["Balatas delanteras", "Balatas traseras", "Disco de freno", "Cilindro maestro", "Mangueras de freno"],
    "Suspensión": ["Amortiguador delantero", "Amortiguador trasero", "Rótula", "Terminal de dirección", "Resorte"],
    "Motor": ["Banda de distribución", "Bomba de agua", "Junta de cabeza", "Bujías", "Termostato"],
    "Eléctrico": ["Batería", "Alternador", "Marcha", "Cables de bujía", "Bobina de ignición"],
    "Filtros": ["Filtro de aceite", "Filtro de aire", "Filtro de gasolina", "Filtro de cabina"],
    "Lubricantes": ["Aceite 20W50", "Aceite 5W30", "Anticongelante", "Aceite de transmisión"],
    "Transmisión": ["Kit de clutch", "Balero de clutch", "Flecha homocinética", "Cople"],
    "Carrocería": ["Faro delantero", "Calavera", "Espejo lateral", "Cuarto de direccionales"],
}
PASILLO = {"Frenos": "A", "Suspensión": "A", "Motor": "B", "Eléctrico": "B", "Filtros": "C",
           "Lubricantes": "C", "Transmisión": "D", "Carrocería": "D"}
VEHICULOS = [("Nissan", "Tsuru", 1992, 2017), ("Nissan", "Sentra", 2000, 2016), ("Volkswagen", "Jetta", 1999, 2014),
             ("Volkswagen", "Pointer", 2000, 2009), ("Chevrolet", "Chevy", 1994, 2012), ("Chevrolet", "Aveo", 2004, 2017),
             ("Ford", "Ranger", 1998, 2012), ("Toyota", "Corolla", 1998, 2013), ("Honda", "Civic", 1996, 2012)]
# SKU que siempre existen (para las busquedas de demostracion)
SKU_DEMO = [("Frenos", "Balatas delanteras", "Tsuru"), ("Suspensión", "Amortiguador trasero", "Jetta"),
            ("Filtros", "Filtro de aceite", "Chevy"), ("Eléctrico", "Batería", "Ranger"),
            ("Motor", "Bomba de agua", "Sentra")]

RANGO_COSTO = {"Frenos": (70, 280), "Suspensión": (100, 520), "Motor": (70, 500), "Eléctrico": (90, 700),
               "Filtros": (35, 170), "Lubricantes": (60, 300), "Transmisión": (120, 800), "Carrocería": (80, 450)}

ESQUEMA = """
CREATE TABLE proveedores (id_proveedor INTEGER PRIMARY KEY, nombre TEXT NOT NULL, lead_time_dias INTEGER NOT NULL);
CREATE TABLE productos (
    sku TEXT PRIMARY KEY, nombre TEXT NOT NULL, categoria TEXT NOT NULL,
    marca_auto TEXT, modelo_auto TEXT, anio_ini INTEGER, anio_fin INTEGER,
    id_proveedor INTEGER REFERENCES proveedores(id_proveedor),
    costo REAL NOT NULL, precio REAL NOT NULL, stock INTEGER NOT NULL, stock_min INTEGER NOT NULL,
    ubicacion TEXT NOT NULL);
CREATE TABLE clientes (id_cliente INTEGER PRIMARY KEY, nombre TEXT NOT NULL,
    tipo TEXT NOT NULL CHECK (tipo IN ('TALLER','PUBLICO')));
CREATE TABLE ventas (id_venta INTEGER PRIMARY KEY, fecha TEXT NOT NULL, sku TEXT NOT NULL REFERENCES productos(sku),
    cantidad INTEGER NOT NULL, precio_unit REAL NOT NULL, id_cliente INTEGER NOT NULL REFERENCES clientes(id_cliente));
CREATE TABLE movimientos (id_mov INTEGER PRIMARY KEY, fecha TEXT NOT NULL, sku TEXT NOT NULL REFERENCES productos(sku),
    tipo TEXT NOT NULL CHECK (tipo IN ('ENTRADA','SALIDA','MERMA')), cantidad INTEGER NOT NULL, nota TEXT);
"""


def generar_datos():
    rng = np.random.default_rng(SEMILLA)
    proveedores = pd.DataFrame({"id_proveedor": [1, 2, 3, 4],
                                "nombre": ["Distribuidora Central (sim.)", "Refacciones del Valle (sim.)",
                                           "Importadora Norte (sim.)", "Frenos y Suspensión MX (sim.)"],
                                "lead_time_dias": [2, 3, 7, 4]})
    # combinaciones parte-vehiculo: primero las de demostracion, luego aleatorias
    combos = []
    for cat, parte, modelo in SKU_DEMO:
        combos.append((cat, parte, next(v for v in VEHICULOS if v[1] == modelo)))
    todas = [(c, p, v) for c, partes in CATALOGO.items() for p in partes for v in VEHICULOS]
    idx = rng.permutation(len(todas))
    for i in idx:
        if len(combos) >= 160:
            break
        if todas[i] not in combos:
            combos.append(todas[i])

    filas = []
    n = len(combos)
    vivo = np.ones(n, dtype=bool)
    muertos = rng.choice(np.arange(len(SKU_DEMO), n), size=int(0.28 * n), replace=False)   # ~28% sin rotacion
    vivo[muertos] = False
    demanda = np.clip(rng.pareto(1.2, n) * 1.6 + 0.3, 0.3, 38)
    demanda[:len(SKU_DEMO)] = [22, 9, 14, 6, 4]                  # los SKU de demostracion rotan
    demanda[~vivo] = 0.0
    for i, (cat, parte, (marca, modelo, a0, a1)) in enumerate(combos):
        lo, hi = RANGO_COSTO[cat]
        costo = float(np.clip(np.exp(rng.normal(np.log((lo * hi) ** 0.5), 0.45)), lo, hi))
        precio = costo * rng.uniform(1.25, 1.55)
        stock = int(round(demanda[i] * rng.uniform(0.05, 5))) if vivo[i] else int(rng.integers(2, 16))
        if i < len(SKU_DEMO):
            stock = [14, 6, 25, 0, 3][i]                 # demostracion: la bateria Ranger esta agotada
        filas.append({"sku": f"RR-{i + 1:04d}", "nombre": f"{parte} {modelo}", "categoria": cat,
                      "marca_auto": marca, "modelo_auto": modelo, "anio_ini": a0, "anio_fin": a1,
                      "id_proveedor": int(rng.integers(1, 5)), "costo": round(costo, 2), "precio": round(precio, 2),
                      "stock": stock, "stock_min": 0, "ubicacion": f"P{PASILLO[cat]}-E{int(rng.integers(1, 7))}-N{int(rng.integers(1, 5))}"})
    productos = pd.DataFrame(filas)
    clientes = pd.DataFrame({"id_cliente": range(1, 8),
                             "nombre": [f"Taller {i} (sim.)" for i in range(1, 7)] + ["Publico en mostrador"],
                             "tipo": ["TALLER"] * 6 + ["PUBLICO"]})

    ventas, id_v = [], 1
    meses = pd.date_range(end=FECHA_CORTE, periods=12, freq="MS")
    for i, fila in productos.iterrows():
        if demanda[i] == 0:
            continue
        for ini in meses:
            total = int(rng.poisson(demanda[i]))
            while total > 0:
                q = int(min(total, rng.integers(1, 3)))
                dia = int(rng.integers(0, 27))
                cli = int(rng.integers(1, 7)) if rng.random() < 0.62 else 7
                ventas.append({"id_venta": id_v, "fecha": (ini + pd.Timedelta(days=dia)).strftime("%Y-%m-%d"),
                               "sku": fila["sku"], "cantidad": q, "precio_unit": fila["precio"], "id_cliente": cli})
                id_v += 1
                total -= q
    return proveedores, productos, clientes, pd.DataFrame(ventas)


def crear_base():
    if DB.exists():
        DB.unlink()
    prov, prod, cli, ven = generar_datos()
    con = sqlite3.connect(DB)
    con.executescript(ESQUEMA)
    prov.to_sql("proveedores", con, if_exists="append", index=False)
    prod.to_sql("productos", con, if_exists="append", index=False)
    cli.to_sql("clientes", con, if_exists="append", index=False)
    ven.to_sql("ventas", con, if_exists="append", index=False)
    con.commit()
    con.close()
    return DB


def asegurar_base():
    """Devuelve la ruta de la BD; la crea si todavia no existe."""
    return DB if DB.exists() else crear_base()


def consultar(sql, con):
    return pd.read_sql_query(sql, con)


if __name__ == "__main__":
    ruta = crear_base()
    con = sqlite3.connect(ruta)
    print("=== BASE DE DATOS DE INVENTARIO: REFACCIONARIA REYES (DATOS SIMULADOS) ===")
    print(f"Archivo: {ruta.name} | Tablas: proveedores, productos, clientes, ventas, movimientos\n")
    for t in ["proveedores", "productos", "clientes", "ventas", "movimientos"]:
        print(f"  {t:<12} {con.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]:>6} registros")

    print("\n--- Q1. Resumen de inventario ---")
    print(consultar("""SELECT COUNT(*) AS skus, SUM(stock) AS unidades,
                       ROUND(SUM(stock*costo),0) AS valor_a_costo_mxn FROM productos""", con).to_string(index=False))

    print("\n--- Q2. Stock sin ninguna venta en 12 meses (stock muerto) ---")
    q2 = consultar("""SELECT COUNT(*) AS skus_sin_venta, SUM(p.stock) AS unidades,
                      ROUND(SUM(p.stock*p.costo),0) AS valor_inmovilizado_mxn,
                      ROUND(100.0*SUM(p.stock*p.costo)/(SELECT SUM(stock*costo) FROM productos),1) AS pct_del_inventario
                      FROM productos p LEFT JOIN ventas v ON v.sku=p.sku WHERE v.sku IS NULL""", con)
    print(q2.to_string(index=False))

    print("\n--- Q3. Top 10 productos por ingreso de los ultimos 12 meses ---")
    print(consultar("""SELECT p.sku, p.nombre, p.ubicacion, SUM(v.cantidad) AS unidades,
                       ROUND(SUM(v.cantidad*v.precio_unit),0) AS ingreso_mxn
                       FROM ventas v JOIN productos p ON p.sku=v.sku GROUP BY p.sku ORDER BY ingreso_mxn DESC LIMIT 10""", con).to_string(index=False))

    print("\n--- Q4. Ventas por tipo de cliente ---")
    print(consultar("""SELECT c.tipo, COUNT(*) AS operaciones, SUM(v.cantidad) AS unidades,
                       ROUND(SUM(v.cantidad*v.precio_unit),0) AS ingreso_mxn
                       FROM ventas v JOIN clientes c ON c.id_cliente=v.id_cliente GROUP BY c.tipo""", con).to_string(index=False))
    con.close()
    print("\nNota: datos simulados. El valor del analisis es mostrar que, con captura real, el negocio puede responder estas 4 preguntas hoy imposibles.")
