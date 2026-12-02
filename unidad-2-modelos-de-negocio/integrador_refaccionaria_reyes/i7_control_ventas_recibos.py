"""
Integrador (Modulo 2.5 - control operativo): ventas, compras, gastos y recibos de Refaccionaria Reyes.

Hoy los recibos son notas de papel y no hay control de lo que entra, sale, se vende o se pierde. Este
modulo agrega, sobre la misma base de datos de inventario:
  - registrar_venta: valida existencias, descuenta stock, crea la NOTA DE VENTA con folio y guarda los datos
    del cliente; genera el recibo en PDF (ticket de 80 mm) listo para imprimir;
  - registrar_compra (egreso de mercancia, con costo promedio ponderado) y registrar_gasto (renta, luz...);
  - estado_resultados: ingresos, costo de ventas, compras, gastos y utilidad del periodo;
  - exportar_para_factura: deja los datos listos para facturar.

IMPORTANTE (facturacion): la nota de venta NO es una factura. Mientras el negocio no este inscrito en el
SAT tampoco puede emitir CFDI; la nota es entonces un control INTERNO y un comprobante de compra no fiscal,
y la exportacion para factura queda lista para cuando se formalice. La factura electronica es el CFDI 4.0: un XML
que debe ser timbrado por un PAC (Proveedor Autorizado de Certificacion) con el certificado de sello digital
del contribuyente; el PDF es solo su representacion. Este script no timbra. Para el volumen de un negocio
chico hay dos caminos: el servicio gratuito del SAT (para bajos volumenes) o un PAC con API (de pago). Los
datos fiscales del cliente (RFC, razon social, regimen, codigo postal fiscal, uso del CFDI) ya se capturan
aqui para no volver a teclearlos. Confirmar con el contador: regimen del negocio, claves SAT por producto
y si los precios incluyen IVA.

DATOS SIMULADOS: RFC, regimen y codigo postal del cliente del ejemplo son ficticios.
Usa fpdf2 (PDF) y los datos de la base (ejecuta i0 la primera vez si no existe).

Uso:  python i7_control_ventas_recibos.py                 # demostracion (trabaja sobre una COPIA de la base)
      python i7_control_ventas_recibos.py venta --items RR-0001:2,RR-0004:1 --cliente 1 --pago TRANSFERENCIA --factura
      python i7_control_ventas_recibos.py reporte --desde 2026-11-01 --hasta 2026-11-30
Crea: recibo_<folio>.pdf (en la carpeta desde donde se ejecuta)
"""
import argparse
import json
import shutil
import sqlite3
from datetime import date
from pathlib import Path

import pandas as pd
from fpdf import FPDF

from i0_base_datos_inventario import DB, FECHA_CORTE, asegurar_base

PRECIOS_INCLUYEN_IVA = True            # SUPUESTO: confirmar con el contador
TASA_IVA = 0.16
RFC_NEGOCIO = "(por definir)"
DOMICILIO = "Cerro de la Estrella, sección 2, Iztapalapa, CDMX"
FORMA_PAGO_SAT = {"EFECTIVO": "01", "TRANSFERENCIA": "03", "TARJETA": "04 o 28 (credito/debito: confirmar)", "CREDITO": "99 (por definir)"}

ESQUEMA_POS = """
CREATE TABLE IF NOT EXISTS notas_venta (
    folio INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT NOT NULL, id_cliente INTEGER NOT NULL REFERENCES clientes(id_cliente),
    total REAL NOT NULL, forma_pago TEXT NOT NULL CHECK (forma_pago IN ('EFECTIVO','TRANSFERENCIA','TARJETA','CREDITO')),
    requiere_factura INTEGER NOT NULL DEFAULT 0, cfdi_uuid TEXT, estatus TEXT NOT NULL DEFAULT 'EMITIDA');
CREATE TABLE IF NOT EXISTS compras (
    id_compra INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT NOT NULL, id_proveedor INTEGER REFERENCES proveedores(id_proveedor),
    sku TEXT NOT NULL REFERENCES productos(sku), cantidad INTEGER NOT NULL, costo_unit REAL NOT NULL, folio_proveedor TEXT);
CREATE TABLE IF NOT EXISTS gastos (
    id_gasto INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT NOT NULL, categoria TEXT NOT NULL, concepto TEXT NOT NULL, monto REAL NOT NULL);
"""


class StockInsuficiente(Exception):
    pass


def columnas(con, tabla):
    return {r[1] for r in con.execute(f"PRAGMA table_info({tabla})")}


def preparar(con):
    """Agrega las tablas y columnas del control operativo sin tocar los datos existentes."""
    con.executescript(ESQUEMA_POS)
    if "folio" not in columnas(con, "ventas"):
        con.execute("ALTER TABLE ventas ADD COLUMN folio INTEGER")
    for col in ("rfc", "razon_social", "regimen_fiscal", "cp_fiscal", "uso_cfdi"):
        if col not in columnas(con, "clientes"):
            con.execute(f"ALTER TABLE clientes ADD COLUMN {col} TEXT")
    con.commit()


def registrar_venta(con, items, id_cliente, forma_pago, requiere_factura=False, fecha=None):
    fecha = fecha or date.today().isoformat()
    filas = []
    for sku, cant in items:
        r = con.execute("SELECT sku, nombre, precio, stock FROM productos WHERE sku = ?", (sku,)).fetchone()
        if not r:
            raise ValueError(f"El SKU {sku} no existe")
        if cant <= 0:
            raise ValueError("La cantidad debe ser mayor a cero")
        if r[3] < cant:
            raise StockInsuficiente(f"{r[1]} ({sku}): hay {r[3]} y se piden {cant}")
        filas.append((*r, cant))
    total = round(sum(p * c for _, _, p, _, c in filas), 2)
    folio = con.execute("INSERT INTO notas_venta (fecha, id_cliente, total, forma_pago, requiere_factura) VALUES (?,?,?,?,?)",
                        (fecha, id_cliente, total, forma_pago, int(requiere_factura))).lastrowid
    for sku, nombre, precio, _, cant in filas:
        con.execute("INSERT INTO ventas (fecha, sku, cantidad, precio_unit, id_cliente, folio) VALUES (?,?,?,?,?,?)",
                    (fecha, sku, cant, precio, id_cliente, folio))
        con.execute("UPDATE productos SET stock = stock - ? WHERE sku = ?", (cant, sku))
        con.execute("INSERT INTO movimientos (fecha, sku, tipo, cantidad, nota) VALUES (?,?,?,?,?)", (fecha, sku, "SALIDA", cant, f"Venta folio {folio}"))
    con.commit()
    return folio, total


def registrar_compra(con, id_proveedor, items, folio_proveedor=None, fecha=None):
    """items: lista de (sku, cantidad, costo_unitario). Actualiza el costo con promedio ponderado."""
    fecha = fecha or date.today().isoformat()
    total = 0.0
    for sku, cant, costo_u in items:
        stock, costo = con.execute("SELECT stock, costo FROM productos WHERE sku = ?", (sku,)).fetchone()
        nuevo_costo = round((stock * costo + cant * costo_u) / (stock + cant), 2)
        con.execute("INSERT INTO compras (fecha, id_proveedor, sku, cantidad, costo_unit, folio_proveedor) VALUES (?,?,?,?,?,?)",
                    (fecha, id_proveedor, sku, cant, costo_u, folio_proveedor))
        con.execute("UPDATE productos SET stock = stock + ?, costo = ? WHERE sku = ?", (cant, nuevo_costo, sku))
        con.execute("INSERT INTO movimientos (fecha, sku, tipo, cantidad, nota) VALUES (?,?,?,?,?)", (fecha, sku, "ENTRADA", cant, f"Compra {folio_proveedor or ''}".strip()))
        total += cant * costo_u
    con.commit()
    return round(total, 2)


def registrar_gasto(con, categoria, concepto, monto, fecha=None):
    con.execute("INSERT INTO gastos (fecha, categoria, concepto, monto) VALUES (?,?,?,?)", (fecha or date.today().isoformat(), categoria, concepto, monto))
    con.commit()


def estado_resultados(con, desde, hasta):
    q = lambda sql: con.execute(sql, (desde, hasta)).fetchone()[0] or 0.0
    ingresos = q("SELECT SUM(cantidad*precio_unit) FROM ventas WHERE fecha BETWEEN ? AND ?")
    costo_ventas = q("SELECT SUM(v.cantidad*p.costo) FROM ventas v JOIN productos p ON p.sku=v.sku WHERE v.fecha BETWEEN ? AND ?")
    compras = q("SELECT SUM(cantidad*costo_unit) FROM compras WHERE fecha BETWEEN ? AND ?")
    gastos = q("SELECT SUM(monto) FROM gastos WHERE fecha BETWEEN ? AND ?")
    return {"Ingresos por ventas": ingresos, "Costo de lo vendido (costo actual)": costo_ventas,
            "Utilidad bruta": ingresos - costo_ventas, "Gastos de operacion": gastos,
            "Utilidad operativa": ingresos - costo_ventas - gastos,
            "Egreso por compras de mercancia": compras, "Flujo simple (ingresos - compras - gastos)": ingresos - compras - gastos}


def generar_recibo_pdf(con, folio, ruta):
    n = con.execute("SELECT fecha, total, forma_pago, requiere_factura, id_cliente FROM notas_venta WHERE folio = ?", (folio,)).fetchone()
    fecha, total, pago, factura, id_cli = n
    cliente = con.execute("SELECT nombre FROM clientes WHERE id_cliente = ?", (id_cli,)).fetchone()[0]
    lineas = con.execute("SELECT p.nombre, v.cantidad, v.precio_unit FROM ventas v JOIN productos p ON p.sku=v.sku WHERE v.folio = ?", (folio,)).fetchall()
    pdf = FPDF(unit="mm", format=(80, 74 + 11 * len(lineas)))
    pdf.set_auto_page_break(False)
    pdf.set_margins(4, 4, 4)
    pdf.add_page()

    def linea(texto, estilo="", tam=8, alin="L", alto=4.2, multi=False):
        pdf.set_font("Helvetica", estilo, tam)
        if multi:
            pdf.multi_cell(0, alto, texto, align=alin, new_x="LMARGIN", new_y="NEXT")
        else:
            pdf.cell(0, alto, texto, align=alin, new_x="LMARGIN", new_y="NEXT")

    linea("REFACCIONARIA REYES", "B", 12, "C", 6)
    linea(DOMICILIO, "", 7, "C", multi=True)
    if not RFC_NEGOCIO.startswith("("):                  # solo si el negocio ya tiene RFC
        linea(f"RFC: {RFC_NEGOCIO}", "", 7, "C")
    linea("-" * 44, "", 7, "C", 3)
    linea(f"NOTA DE VENTA   Folio: {folio:06d}", "B", 9)
    linea(f"Fecha: {fecha}")
    linea(f"Cliente: {cliente}", multi=True)
    linea("-" * 44, "", 7, "C", 3)
    for nombre, cant, precio in lineas:
        linea(nombre, "B", 8, multi=True)
        linea(f"{cant} x ${precio:,.2f} = ${cant * precio:,.2f}", "", 8, "R")
    linea("-" * 44, "", 7, "C", 3)
    linea(f"TOTAL: ${total:,.2f}", "B", 11, "R", 6)
    linea(f"Forma de pago: {pago}")
    linea("Factura solicitada: se emitirá CFDI 4.0 por separado." if factura else "¿Necesitas factura? Pídela con tus datos fiscales.", multi=True)
    linea("Documento sin validez fiscal.", "I", 7, "C")
    linea("Gracias por tu compra", "B", 9, "C", 6)
    pdf.output(str(ruta))
    return ruta


def exportar_para_factura(con, folio):
    fecha, total, pago, factura, id_cli = con.execute("SELECT fecha, total, forma_pago, requiere_factura, id_cliente FROM notas_venta WHERE folio = ?", (folio,)).fetchone()
    nombre, rfc, razon, regimen, cp, uso = con.execute("SELECT nombre, rfc, razon_social, regimen_fiscal, cp_fiscal, uso_cfdi FROM clientes WHERE id_cliente = ?", (id_cli,)).fetchone()
    lineas = con.execute("SELECT p.sku, p.nombre, v.cantidad, v.precio_unit FROM ventas v JOIN productos p ON p.sku=v.sku WHERE v.folio = ?", (folio,)).fetchall()
    subtotal = round(total / (1 + TASA_IVA), 2) if PRECIOS_INCLUYEN_IVA else total
    receptor = {"rfc": rfc, "nombre_razon_social": razon, "regimen_fiscal": regimen, "cp_fiscal": cp, "uso_cfdi": uso}
    faltantes = [k for k, v in receptor.items() if not v]
    datos = {"folio_interno": folio, "fecha": fecha, "emisor": {"rfc": RFC_NEGOCIO, "regimen_fiscal": "(confirmar con el contador)"},
             "receptor": receptor,
             "conceptos": [{"sku": s, "descripcion": n, "cantidad": c, "valor_unitario": p, "clave_prod_serv": "POR_ASIGNAR",
                            "clave_unidad": "H87 (pieza)"} for s, n, c, p in lineas],
             "subtotal": subtotal, "iva": round(total - subtotal, 2), "total": total,
             "metodo_pago": "PPD" if pago == "CREDITO" else "PUE", "forma_pago_sat": FORMA_PAGO_SAT[pago],
             "requiere_factura": bool(factura), "faltantes": faltantes + (["rfc_emisor"] if RFC_NEGOCIO.startswith("(") else [])}
    datos["listo_para_timbrar"] = not datos["faltantes"]
    return datos


def main_demo():
    ruta = Path("refaccionaria_reyes_demo.db")
    shutil.copy(asegurar_base(), ruta)                    # la demostracion NO modifica la base principal
    con = sqlite3.connect(ruta)
    preparar(con)
    hoy = FECHA_CORTE.strftime("%Y-%m-%d")
    con.execute("UPDATE clientes SET rfc='TUS010101AB1', razon_social='TALLER UNO SIMULADO SA DE CV', regimen_fiscal='601', "
                "cp_fiscal='09000', uso_cfdi='G03' WHERE id_cliente = 1")           # datos FICTICIOS
    con.commit()
    print("=== CONTROL DE VENTAS, COMPRAS, GASTOS Y RECIBOS: REFACCIONARIA REYES (DATOS SIMULADOS) ===")
    print("(la demostracion trabaja sobre una copia; la base principal no se modifica)\n")

    sku_bat = "RR-0004"
    print("1) Intento de venta sin existencias:")
    try:
        registrar_venta(con, [(sku_bat, 1)], 7, "EFECTIVO", fecha=hoy)
    except StockInsuficiente as e:
        print(f"   VENTA RECHAZADA: {e}\n")

    costo = con.execute("SELECT costo FROM productos WHERE sku = ?", (sku_bat,)).fetchone()[0]
    total_compra = registrar_compra(con, 1, [(sku_bat, 6, costo)], "F-SIM-001", fecha=hoy)
    print(f"2) Compra al proveedor: 6 pzas de {sku_bat} por ${total_compra:,.2f} (egreso registrado, stock actualizado).\n")

    f1, t1 = registrar_venta(con, [("RR-0001", 2), (sku_bat, 1)], 1, "TRANSFERENCIA", requiere_factura=True, fecha=hoy)
    f2, t2 = registrar_venta(con, [("RR-0003", 1)], 7, "EFECTIVO", fecha=hoy)
    print(f"3) Ventas registradas: folio {f1:06d} por ${t1:,.2f} (taller, pide factura) y folio {f2:06d} por ${t2:,.2f} (mostrador).")
    pdf = generar_recibo_pdf(con, f1, f"recibo_{f1:06d}.pdf")
    print(f"   Recibo generado: {pdf}\n")

    print("4) Datos para facturar el folio", f"{f1:06d}", "(NO es un CFDI; solo aplica cuando el negocio este inscrito en el SAT y se timbre con un PAC o con el servicio del SAT):")
    datos = exportar_para_factura(con, f1)
    print(json.dumps({k: datos[k] for k in ("receptor", "subtotal", "iva", "total", "metodo_pago", "forma_pago_sat", "faltantes", "listo_para_timbrar")}, indent=2, ensure_ascii=False))

    for cat, concepto, monto in [("Renta", "Renta del local (simulado)", 8000.0), ("Servicios", "Luz e internet (simulado)", 1500.0), ("Reparto", "Mantenimiento de la bicicleta (simulado)", 250.0)]:
        registrar_gasto(con, cat, concepto, monto, fecha=hoy)
    print("\n5) Estado de resultados de noviembre de 2026 (ventas simuladas + operaciones de esta demostracion):")
    er = estado_resultados(con, "2026-11-01", "2026-11-30")
    print(pd.Series(er).map("${:,.0f}".format).to_string())
    print("\nNota: el costo de lo vendido usa el costo actual del producto (aproximacion).")
    con.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Control de ventas, compras, gastos y recibos")
    ap.add_argument("accion", nargs="?", default="demo", choices=["demo", "venta", "reporte"])
    ap.add_argument("--db", default=str(DB))
    ap.add_argument("--items", help="SKU:CANT separados por coma, ej. RR-0001:2,RR-0004:1")
    ap.add_argument("--cliente", type=int, default=7)
    ap.add_argument("--pago", default="EFECTIVO", choices=list(FORMA_PAGO_SAT))
    ap.add_argument("--factura", action="store_true")
    ap.add_argument("--desde", default=date.today().replace(day=1).isoformat())
    ap.add_argument("--hasta", default=date.today().isoformat())
    a = ap.parse_args()
    if a.accion == "demo":
        main_demo()
    else:
        con = sqlite3.connect(a.db)
        preparar(con)
        if a.accion == "venta":
            items = [(s, int(c)) for s, c in (x.split(":") for x in a.items.split(","))]
            folio, total = registrar_venta(con, items, a.cliente, a.pago, a.factura)
            print(f"Folio {folio:06d} | Total ${total:,.2f} | {generar_recibo_pdf(con, folio, f'recibo_{folio:06d}.pdf')}")
        else:
            print(pd.Series(estado_resultados(con, a.desde, a.hasta)).map("${:,.0f}".format).to_string())
        con.close()
