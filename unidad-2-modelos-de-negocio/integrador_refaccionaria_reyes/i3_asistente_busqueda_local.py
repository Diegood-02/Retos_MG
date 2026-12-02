"""
Integrador (Modulo 2.2 - patron Larga Cola / To-Be con IA local): asistente de busqueda para el
mostrador de Refaccionaria Reyes.

El asistente recibe lo que dice el cliente en lenguaje natural ("balatas delanteras tsuru 2005"),
separa la PIEZA del VEHICULO, busca la pieza con TF-IDF de n-gramas de caracteres (tolera plurales,
sinonimos y erratas), prioriza el modelo del vehiculo, filtra por anio y responde donde esta la
pieza (pasillo-estante-nivel). Corre 100% LOCAL (sin internet ni nube), con scikit-learn.

Fase futura (simulada aqui como texto): enviar la ubicacion a luces LED del anaquel mediante sensores,
y reemplazar TF-IDF por un modelo local de embeddings/LLM.

Usa los datos SIMULADOS de la base (ejecuta i0 la primera vez si no existe).
Uso:  python i3_asistente_busqueda_local.py
"""
import re
import sqlite3
import unicodedata

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from i0_base_datos_inventario import asegurar_base

SINONIMOS = {"balata": "balatas pastilla freno", "balatas": "balatas pastilla freno", "pastillas": "balatas pastilla freno",
             "pastilla": "balatas pastilla freno", "amortiguador": "amortiguador suspension", "bateria": "bateria acumulador",
             "acumulador": "bateria", "clutch": "kit clutch embrague", "embrague": "kit clutch", "foco": "faro",
             "faro": "faro luz"}
UMBRAL_CONFIANZA = 0.45
PESO_MODELO = 0.25


def normalizar(t):
    t = unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9 ]", " ", t)


def expandir(t):
    return " ".join(SINONIMOS.get(p, p) for p in normalizar(t).split())


class AsistenteMostrador:
    def __init__(self):
        con = sqlite3.connect(asegurar_base())
        self.df = pd.read_sql_query("""SELECT p.*, pr.nombre AS proveedor, pr.lead_time_dias FROM productos p
                                       JOIN proveedores pr ON pr.id_proveedor=p.id_proveedor""", con)
        con.close()
        self.df["parte"] = [n.replace(m, "").strip() for n, m in zip(self.df["nombre"], self.df["modelo_auto"])]
        texto = (self.df["parte"] + " " + self.df["categoria"]).map(expandir)
        self.vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4))
        self.matriz = self.vec.fit_transform(texto)
        self.modelos = {normalizar(m): m for m in self.df["modelo_auto"].unique()}

    def buscar(self, consulta, top=3):
        anio = next((int(a) for a in re.findall(r"\b(19\d{2}|20\d{2})\b", consulta)), None)
        palabras = normalizar(consulta).split()
        modelo = next((self.modelos[p] for p in palabras if p in self.modelos), None)
        pieza = " ".join(p for p in palabras if p not in self.modelos and not re.fullmatch(r"(19|20)\d{2}", p))
        sim = cosine_similarity(self.vec.transform([expandir(pieza)]), self.matriz).ravel()
        d = self.df.assign(similitud=sim)
        if modelo:
            d["similitud"] = d["similitud"] + PESO_MODELO * (d["modelo_auto"] == modelo)
        if anio:
            d = d[(d["anio_ini"] <= anio) & (d["anio_fin"] >= anio)]
        res = d.sort_values("similitud", ascending=False).head(top).copy()
        res.attrs["modelo"] = modelo
        return res, anio

    @staticmethod
    def comando_led(ubicacion):
        p, e, n = ubicacion.split("-")
        return f'{{"zona":"{p}","estante":"{e}","nivel":"{n}","led":"ON","color":"verde","segundos":30}}'

    def responder(self, consulta):
        res, anio = self.buscar(consulta)
        print(f'Cliente: "{consulta}"' + (f"  (anio detectado: {anio})" if anio else ""))
        for i, (_, r) in enumerate(res.iterrows(), 1):
            disp = f"{r['stock']} pzas" if r["stock"] > 0 else "SIN STOCK"
            print(f"  {i}. {r['nombre']} [{r['sku']}] | puntaje {r['similitud']:.2f} | ${r['precio']:,.2f} | {disp} | ubicacion {r['ubicacion']}")
        mejor, modelo = res.iloc[0], res.attrs.get("modelo")
        if mejor["similitud"] < UMBRAL_CONFIANZA:
            print("  -> Asistente: no encuentro una coincidencia clara; pide marca, modelo y anio del vehiculo.")
        elif modelo and mejor["modelo_auto"] != modelo:
            print(f"  -> Asistente: NO tengo esa pieza para {modelo}. La mas parecida es {mejor['nombre']} en {mejor['ubicacion']}; "
                  "verificar compatibilidad antes de ofrecerla o pedir al proveedor.")
        elif mejor["stock"] > 0:
            print(f"  -> Asistente: esta en {mejor['ubicacion']}. LED (fase 2): {self.comando_led(mejor['ubicacion'])}")
        else:
            print(f"  -> Asistente: AGOTADO. Sugerir pedido a {mejor['proveedor']} (entrega en {mejor['lead_time_dias']} dias) y ofrecer alternativa.")
        print()


if __name__ == "__main__":
    print("=== ASISTENTE DE BUSQUEDA LOCAL (IA EN EL MOSTRADOR): REFACCIONARIA REYES ===")
    print("Catalogo simulado | Modelo local TF-IDF (sin internet)\n")
    a = AsistenteMostrador()
    for consulta in ["balatas delanteras tsuru 2005", "amortiguador trasero jetta", "filtro aceite chevy 2003",
                     "bateria ranger 2010", "pastillas de freno sentra", "algo para mi carro que hace ruido"]:
        a.responder(consulta)
