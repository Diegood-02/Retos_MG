"""
Integrador (Modulo 2.1 - unit economics / analisis de datos): clasificacion ABC-XYZ del
inventario de Refaccionaria Reyes, costo de la merma y politica de reposicion.

  ABC : por ingreso de los ultimos 12 meses (A = 80% del ingreso, B = siguiente 15%, C = ultimo 5%)
  XYZ : por variabilidad mensual de la demanda (CV <= 0.5 X, <= 1.0 Y, > 1.0 Z)
  D   : sin ninguna venta en 12 meses (stock muerto = merma economica)
  Politica de reposicion: punto de reorden = demanda diaria * lead time + stock de seguridad
                          stock de seguridad = z * sigma_diaria * sqrt(lead time), z = 1.65 (95%)

Usa los datos SIMULADOS de la base (ejecuta i0 la primera vez si no existe).
Uso:  python i2_abc_xyz_reposicion.py
Crea: reposicion_sugerida.csv (en la carpeta desde donde se ejecuta)
"""
import sqlite3

import numpy as np
import pandas as pd

from i0_base_datos_inventario import asegurar_base, FECHA_CORTE

Z_95 = 1.65
RECUPERACION_LIQUIDACION = 0.40      # supuesto: se recupera 40% del costo al liquidar el stock muerto


def cargar():
    con = sqlite3.connect(asegurar_base())
    prod = pd.read_sql_query("""SELECT p.*, pr.lead_time_dias FROM productos p
                                JOIN proveedores pr ON pr.id_proveedor = p.id_proveedor""", con)
    ven = pd.read_sql_query("SELECT * FROM ventas", con, parse_dates=["fecha"])
    con.close()
    return prod, ven


def clasificar(prod, ven):
    ven = ven.copy()
    ven["mes"] = ven["fecha"].dt.to_period("M")
    ven["ingreso"] = ven["cantidad"] * ven["precio_unit"]
    ing = ven.groupby("sku")["ingreso"].sum().sort_values(ascending=False)
    acum = ing.cumsum() / ing.sum()
    abc = pd.Series(np.where(acum <= 0.80, "A", np.where(acum <= 0.95, "B", "C")), index=ing.index)
    # el primer SKU que cruza el 80% tambien es A
    abc[(acum.shift(1, fill_value=0) < 0.80)] = "A"
    mensual = ven.pivot_table(index="sku", columns="mes", values="cantidad", aggfunc="sum", fill_value=0)
    media, desv = mensual.mean(axis=1), mensual.std(axis=1, ddof=0)
    cv = (desv / media).replace([np.inf], np.nan)
    xyz = pd.Series(np.where(cv <= 0.5, "X", np.where(cv <= 1.0, "Y", "Z")), index=cv.index)
    df = prod.set_index("sku").copy()
    df["ingreso_12m"] = ing
    df["unidades_12m"] = ven.groupby("sku")["cantidad"].sum()
    df["ABC"] = abc
    df["XYZ"] = xyz
    df["sigma_mensual"] = desv
    df["ABC"] = df["ABC"].fillna("D")
    df["XYZ"] = df["XYZ"].fillna("-")
    df[["ingreso_12m", "unidades_12m", "sigma_mensual"]] = df[["ingreso_12m", "unidades_12m", "sigma_mensual"]].fillna(0)
    return df


def reposicion(df):
    d = df.copy()
    d["demanda_diaria"] = d["unidades_12m"] / 365
    sigma_d = d["sigma_mensual"] / np.sqrt(30)
    d["stock_seguridad"] = np.ceil(Z_95 * sigma_d * np.sqrt(d["lead_time_dias"]))
    d["punto_reorden"] = np.ceil(d["demanda_diaria"] * d["lead_time_dias"] + d["stock_seguridad"])
    d["pedir"] = np.maximum(0, d["punto_reorden"] - d["stock"]).astype(int)
    return d


if __name__ == "__main__":
    prod, ven = cargar()
    df = reposicion(clasificar(prod, ven))
    valor = (df["stock"] * df["costo"])
    print("=== ANALISIS ABC-XYZ, MERMA Y REPOSICION: REFACCIONARIA REYES (DATOS SIMULADOS) ===\n")

    print("--- Matriz ABC x XYZ (numero de SKU) ---")
    print(pd.crosstab(df["ABC"], df["XYZ"], margins=True, margins_name="Total").to_string())

    print("\n--- Valor del inventario por clase ABC ---")
    res = df.assign(valor=valor).groupby("ABC").agg(skus=("stock", "size"), unidades=("stock", "sum"),
                                                   valor_costo_mxn=("valor", "sum"), ingreso_12m=("ingreso_12m", "sum")).round(0)
    res["pct_valor_inventario"] = (res["valor_costo_mxn"] / valor.sum() * 100).round(1)
    print(res.to_string())

    muerto = df[df["ABC"] == "D"]
    v_muerto = (muerto["stock"] * muerto["costo"]).sum()
    print("\n--- Merma economica: stock muerto (sin ventas en 12 meses) ---")
    print(f"SKU sin rotacion: {len(muerto)} de {len(df)} ({len(muerto) / len(df):.0%}) | Unidades: {int(muerto['stock'].sum())}")
    print(f"Capital inmovilizado a costo: ${v_muerto:,.0f} MXN ({v_muerto / valor.sum():.1%} del inventario)")
    print(f"Si se liquida recuperando {RECUPERACION_LIQUIDACION:.0%} del costo: se libera ${v_muerto * RECUPERACION_LIQUIDACION:,.0f} MXN y se pierde ${v_muerto * (1 - RECUPERACION_LIQUIDACION):,.0f} MXN")

    sug = df[(df["ABC"].isin(["A", "B"])) & (df["pedir"] > 0)].sort_values("pedir", ascending=False)
    print(f"\n--- Politica de reposicion: {len(sug)} SKU de clase A/B por debajo de su punto de reorden (se muestran hasta 10) ---")
    cols = ["nombre", "ABC", "XYZ", "stock", "stock_seguridad", "punto_reorden", "pedir", "lead_time_dias"]
    sug = df[(df["ABC"].isin(["A", "B"])) & (df["pedir"] > 0)].sort_values("pedir", ascending=False)
    print(sug[cols].head(10).to_string() if len(sug) else "Ningun SKU A/B por debajo de su punto de reorden.")
    df.reset_index()[["sku", "nombre", "ABC", "XYZ", "stock", "stock_seguridad", "punto_reorden", "pedir"]].to_csv(
        "reposicion_sugerida.csv", index=False, encoding="utf-8")
    print(f"\nPolitica: NO recomprar clase D; reponer A/B al llegar al punto de reorden. CSV: reposicion_sugerida.csv ({len(df)} SKU)")
