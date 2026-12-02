"""
Integrador (Modulo 2.3 - mercadotecnia): agente de marketing de Refaccionaria Reyes.

Hoy las publicaciones (Facebook, perfil de Google y estados de WhatsApp) se hacen a mano: una pieza sobre
cartulina verde, con descripcion, precio y una imagen del negocio. Este script automatiza ESE formato:
  1) DECIDE que publicar segun el inventario: piezas de alta rotacion, piezas paradas (promocion para
     liberar capital) y notas informativas;
  2) REDACTA el texto (plantillas; si hay modelo local disponible, lo refina con un guardrail que
     conserva todas las cifras);
  3) COMPONE la imagen 1080x1920 (fondo verde tipo cartulina + pieza + descripcion + precio) con Pillow;
  4) deja todo como BORRADOR pendiente de aprobacion del dueno. NUNCA publica solo.

Por que Pillow y no un modelo generativo de imagenes: el precio y el nombre deben salir exactos y la
foto debe ser la pieza REAL (no una pieza inventada por IA, que seria publicidad enganosa). Una
composicion es instantanea, corre en la PC sin GPU y no usa memoria del modelo de lenguaje.

Fotos: colocar la foto real de cada pieza en  fotos/<SKU>.jpg  (junto a este script). Sin foto, se dibuja un
marcador. Imagen de fondo opcional del negocio: assets/fondo_refaccionaria.jpg. Mejora futura: recortar el
fondo de la foto con un modelo local (por ejemplo rembg).

Publicar sigue siendo manual (30 s por publicacion). Un estado de WhatsApp de un numero personal no se
puede automatizar de forma oficial; recomendacion: usar WhatsApp Business con un numero propio del negocio.

Usa los datos SIMULADOS de la base (ejecuta i0 la primera vez si no existe).
Uso:  python i6_agente_marketing.py
Crea: marketing/plan_semana.md y marketing/*.jpg (en la carpeta desde donde se ejecuta)
"""
import re
import sqlite3
import unicodedata
from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont, ImageOps

from i0_base_datos_inventario import asegurar_base

AQUI = Path(__file__).parent
FOTOS = AQUI / "fotos"
FONDO_NEGOCIO = AQUI / "assets" / "fondo_refaccionaria.jpg"
W, H = 1080, 1920
VERDE_OSC, VERDE_TXT, BLANCO, ROJO = (22, 92, 48), (28, 110, 58), (255, 255, 255), (200, 40, 40)
WHATSAPP_NEGOCIO = "(por definir)"                 # idealmente un numero propio del negocio
DESCUENTO_PROMO = 0.20                             # decision del dueno; nunca bajo el costo + 5%

FUENTES_BOLD = ["C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]
FUENTES_REG = ["C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
               "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf"]

NOTAS = [
    {"titulo": "¿Tus frenos rechinan?", "texto": "Un rechinido al frenar puede indicar balatas gastadas. Revísalas con tu mecánico antes de que se dañe el disco."},
    {"titulo": "Filtro de aceite en cada cambio", "texto": "Cambiar el filtro junto con el aceite ayuda a mantener limpio el motor. Sigue el intervalo que marque el manual de tu vehículo."},
]
AVISO_NOTAS = "EJEMPLO: validar el contenido tecnico con un mecanico antes de publicar."


def fuente(tam, negrita=True):
    for ruta in (FUENTES_BOLD if negrita else FUENTES_REG):
        if Path(ruta).exists():
            return ImageFont.truetype(ruta, tam)
    return ImageFont.load_default(size=tam)


def envolver(draw, texto, f, ancho):
    lineas, actual = [], ""
    for palabra in texto.split():
        prueba = (actual + " " + palabra).strip()
        if draw.textlength(prueba, font=f) <= ancho:
            actual = prueba
        else:
            lineas.append(actual)
            actual = palabra
    if actual:
        lineas.append(actual)
    return lineas


def centrado(draw, y, texto, f, color, ancho=W - 220, interlineado=1.15):
    for linea in envolver(draw, texto, f, ancho):
        draw.text((W / 2, y), linea, font=f, fill=color, anchor="ma")
        y += int(f.size * interlineado)
    return y


def fondo_cartulina():
    textura = ImageOps.colorize(Image.effect_noise((W, H), 22), (36, 128, 60), (78, 186, 96))   # cartulina verde
    if FONDO_NEGOCIO.exists():                                                                    # imagen del negocio, tenue
        img = ImageOps.fit(Image.open(FONDO_NEGOCIO).convert("RGB"), (W, H))
        textura = Image.blend(textura, img, 0.22)
    return textura


def foto_o_marcador(img, draw, sku, caja):
    x0, y0, x1, y1 = caja
    ruta = next((p for p in (FOTOS / f"{sku}.jpg", FOTOS / f"{sku}.png") if p.exists()), None)
    if ruta:
        foto = ImageOps.contain(Image.open(ruta).convert("RGB"), (x1 - x0, y1 - y0))
        img.paste(foto, (x0 + (x1 - x0 - foto.width) // 2, y0 + (y1 - y0 - foto.height) // 2))
        return True
    draw.rounded_rectangle(caja, radius=24, fill=(235, 235, 235), outline=(170, 170, 170), width=4)
    centrado(draw, (y0 + y1) // 2 - 60, "[Aqui va la foto real de la pieza]", fuente(46, False), (110, 110, 110), ancho=x1 - x0 - 80)
    centrado(draw, (y0 + y1) // 2 + 30, f"fotos/{sku}.jpg", fuente(38, False), (140, 140, 140))
    return False


def precio_txt(v):
    return f"${v:,.2f}"


def crear_creativo(item, ruta):
    img = fondo_cartulina()
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 230), fill=VERDE_OSC)                                                   # encabezado
    d.text((W / 2, 55), "REFACCIONARIA REYES", font=fuente(78), fill=BLANCO, anchor="ma")
    d.text((W / 2, 150), "Cerro de la Estrella, Iztapalapa", font=fuente(40, False), fill=(215, 240, 220), anchor="ma")
    d.rounded_rectangle((70, 290, W - 70, 1560), radius=36, fill=BLANCO)                          # tarjeta
    if item["tipo"] == "NOTA INFORMATIVA":
        d.rounded_rectangle((70, 290, W - 70, 400), radius=36, fill=VERDE_TXT)
        d.text((W / 2, 318), "DATO ÚTIL", font=fuente(56), fill=BLANCO, anchor="ma")
        y = centrado(d, 560, item["titulo"], fuente(96), VERDE_TXT, ancho=W - 240)
        centrado(d, y + 70, item["texto"], fuente(62, False), (50, 50, 50), ancho=W - 240, interlineado=1.4)
    else:
        promo = item["tipo"] == "PROMOCION PIEZA PARADA"
        etiqueta = "PROMOCIÓN" if promo else "DISPONIBLE HOY"
        d.rounded_rectangle((70, 290, W - 70, 400), radius=36, fill=ROJO if promo else VERDE_TXT)
        d.text((W / 2, 318), etiqueta, font=fuente(56), fill=BLANCO, anchor="ma")
        foto_o_marcador(img, d, item["sku"], (130, 440, W - 130, 1110))
        y = centrado(d, 1150, item["nombre"], fuente(72), (30, 30, 30))
        compat = f"{item['marca_auto']} {item['modelo_auto']} {item['anio_ini']}-{item['anio_fin']}"
        y = centrado(d, y + 6, compat, fuente(44, False), (80, 80, 80))
        if promo:                                                  # precio anterior tachado arriba, precio promo abajo
            viejo = precio_txt(item["precio"])
            f_viejo = fuente(54, False)
            d.text((W / 2, y + 20), viejo, font=f_viejo, fill=(130, 130, 130), anchor="ma")
            ancho_viejo = d.textlength(viejo, font=f_viejo)
            d.line((W / 2 - ancho_viejo / 2 - 8, y + 44, W / 2 + ancho_viejo / 2 + 8, y + 44), fill=(130, 130, 130), width=5)
            d.text((W / 2, y + 85), precio_txt(item["precio_promo"]), font=fuente(130), fill=ROJO, anchor="ma")
        else:
            d.text((W / 2, y + 50), precio_txt(item["precio"]), font=fuente(140), fill=VERDE_TXT, anchor="ma")
    d.text((W / 2, 1620), "Pregunta por tu pieza en el mostrador", font=fuente(46), fill=BLANCO, anchor="ma")
    d.text((W / 2, 1690), f"WhatsApp: {WHATSAPP_NEGOCIO}", font=fuente(46, False), fill=BLANCO, anchor="ma")
    d.text((W / 2, 1820), "Precios en MXN. Sujetos a disponibilidad.", font=fuente(34, False), fill=(215, 240, 220), anchor="ma")
    img.save(ruta, quality=88)


# ------------------------------ decision, texto y guardrail ------------------------------
def cargar_catalogo():
    con = sqlite3.connect(asegurar_base())
    df = pd.read_sql_query("""SELECT p.sku, p.nombre, p.marca_auto, p.modelo_auto, p.anio_ini, p.anio_fin, p.precio, p.costo, p.stock,
                              COALESCE(SUM(v.cantidad), 0) AS ventas_12m
                              FROM productos p LEFT JOIN ventas v ON v.sku = p.sku GROUP BY p.sku""", con)
    con.close()
    return df


def plan_semana(df):
    top = df[(df["stock"] > 0) & (df["ventas_12m"] > 0)].sort_values("ventas_12m", ascending=False).head(2)
    paradas = df[(df["stock"] > 0) & (df["ventas_12m"] == 0)].assign(capital=lambda d: d["stock"] * d["costo"]).sort_values("capital", ascending=False).head(2)

    def fila(dia, tipo, r):
        d = r.to_dict()
        d.update({"dia": dia, "tipo": tipo})
        if tipo == "PROMOCION PIEZA PARADA":
            d["precio_promo"] = max(round(d["costo"] * 1.05, 2), round(d["precio"] * (1 - DESCUENTO_PROMO), 2))
        return d

    return [fila("Lunes", "PIEZA DE ALTA ROTACION", top.iloc[0]), {"dia": "Martes", "tipo": "NOTA INFORMATIVA", **NOTAS[0]},
            fila("Miércoles", "PROMOCION PIEZA PARADA", paradas.iloc[0]), fila("Jueves", "PIEZA DE ALTA ROTACION", top.iloc[1]),
            fila("Viernes", "PROMOCION PIEZA PARADA", paradas.iloc[1]), {"dia": "Sábado", "tipo": "NOTA INFORMATIVA", **NOTAS[1]}]


def redactar(item):
    if item["tipo"] == "NOTA INFORMATIVA":
        return f"{item['titulo']} {item['texto']} ¿Dudas? Pasa a Refaccionaria Reyes."
    compat = f"{item['marca_auto']} {item['modelo_auto']} ({item['anio_ini']}-{item['anio_fin']})"
    if item["tipo"] == "PROMOCION PIEZA PARADA":
        return (f"PROMO: {item['nombre']} para {compat}. De {precio_txt(item['precio'])} a {precio_txt(item['precio_promo'])} "
                f"hasta agotar existencias. Refaccionaria Reyes, Cerro de la Estrella.")
    return (f"{item['nombre']} para {compat}. Precio: {precio_txt(item['precio'])}. Disponible hoy en Refaccionaria Reyes, "
            f"Cerro de la Estrella. Te la llevamos a tu taller.")


def numeros(txt):
    return re.findall(r"\d[\d,]*\.?\d*", txt)


def conserva_cifras(original, nuevo):
    """Guardrail: el texto reescrito debe conservar TODAS las cifras del original."""
    return all(n in nuevo for n in numeros(original))


def refinar_con_llm(texto):
    """Si hay modelo local, mejora el tono; si cambia una cifra, se descarta y se conserva el original."""
    try:
        import i5_agente_local as agente
        if not agente.servidor_disponible():
            return texto, "plantilla"
        msg = agente.llamar_llm([{"role": "system", "content": "Reescribe el texto para una publicacion de redes: tono cercano, maximo 2 lineas. No cambies precios, nombres ni cifras ni agregues datos."},
                                 {"role": "user", "content": texto}], con_herramientas=False)
        nuevo = (msg.get("content") or "").strip()
        return (nuevo, "modelo local") if nuevo and conserva_cifras(texto, nuevo) else (texto, "plantilla (el modelo altero cifras)")
    except Exception:
        return texto, "plantilla"


if __name__ == "__main__":
    print("=== AGENTE DE MARKETING: REFACCIONARIA REYES (DATOS SIMULADOS) ===")
    salida = Path("marketing")
    salida.mkdir(exist_ok=True)
    plan = plan_semana(cargar_catalogo())
    lineas = ["# Plan de publicaciones de la semana (BORRADOR)", "",
              "Estatus: **BORRADOR, pendiente de aprobacion del dueno**. Nada se publica solo.", "",
              "| Dia | Tipo | Pieza / tema | Texto | Imagen |", "|---|---|---|---|---|"]
    for n, item in enumerate(plan, 1):
        texto, origen = refinar_con_llm(redactar(item))
        dia_ascii = unicodedata.normalize("NFKD", item["dia"]).encode("ascii", "ignore").decode().lower()
        nombre = f"{n:02d}_{dia_ascii}_{item.get('sku', 'nota')}.jpg"
        crear_creativo(item, salida / nombre)
        tema = item.get("nombre") or item["titulo"]
        extra = f" (promo {precio_txt(item['precio_promo'])})" if "precio_promo" in item else ""
        print(f"{item['dia']:<10} {item['tipo']:<24} {tema}{extra} | texto: {origen} | {nombre}")
        lineas.append(f"| {item['dia']} | {item['tipo']} | {tema}{extra} | {texto} | {nombre} |")
    lineas += ["", f"Notas informativas: {AVISO_NOTAS}", f"Descuento de promocion: {DESCUENTO_PROMO:.0%}, nunca por debajo del costo + 5% (decision del dueno)."]
    (salida / "plan_semana.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")

    print(f"\nGuardrail de cifras: {'OK' if conserva_cifras('Precio $127.49', 'Llevatela en $127.49') and not conserva_cifras('Precio $127.49', 'Llevatela en $99') else 'FALLO'}")
    print(f"Borradores y plan guardados en: {salida}/ (pendientes de aprobacion; publicar a mano)")
    if not FONDO_NEGOCIO.exists():
        print("Tip: coloca la imagen del negocio en assets/fondo_refaccionaria.jpg y las fotos reales en fotos/<SKU>.jpg")
