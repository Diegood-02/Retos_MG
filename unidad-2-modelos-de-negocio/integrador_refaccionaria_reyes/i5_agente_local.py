"""
Integrador (Modulo 2.2 / To-Be con IA): agente local de Refaccionaria Reyes con llamada a herramientas.

Un modelo de lenguaje PEQUENO y LOCAL (propuesto: NVIDIA Nemotron 3.5 Bolt E4B, ~4 GB de RAM, corre en
una PC sin GPU) atiende preguntas del mostrador. Regla de diseno: EL MODELO TRADUCE, LA BASE DE DATOS
RESPONDE. El modelo decide que herramienta llamar; precios, existencias y ubicaciones salen siempre de
la base de datos, nunca de la memoria del modelo. Las fechas y horas las calcula el codigo.

Conexion: cualquier servidor compatible con la API de OpenAI (Ollama o llama.cpp), en el mismo equipo.
  LLM_BASE_URL     por defecto http://127.0.0.1:11434/v1   (Ollama; llama.cpp suele usar :8000/v1)
  LLM_MODEL        por defecto nemotron-3.5-bolt            (confirmar el nombre exacto con `ollama list`)
  LLM_TEMPERATURE  por defecto 0.3
Si no hay servidor, el agente usa el MODO RESPALDO (busqueda TF-IDF de i3, sin modelo).
La AUTOPRUEBA levanta un servidor falso y valida el bucle completo de herramientas por HTTP.

Politica de uso: es un asistente del negocio (piezas, existencias, pedidos); no un chat abierto. Esto
tambien lo mantiene dentro de las reglas de WhatsApp Business para bots de IA (solo atencion del negocio).

Uso:  python i5_agente_local.py
"""
import json
import os
import sqlite3
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

import pandas as pd

from i0_base_datos_inventario import asegurar_base
from i3_asistente_busqueda_local import AsistenteMostrador

BASE_URL = os.environ.get("LLM_BASE_URL", "http://127.0.0.1:11434/v1")
MODELO = os.environ.get("LLM_MODEL", "nemotron-3.5-bolt")
TEMPERATURA = float(os.environ.get("LLM_TEMPERATURE", "0.3"))

SYSTEM_PROMPT = (
    "Eres el asistente del mostrador de Refaccionaria Reyes (Cerro de la Estrella, Iztapalapa). "
    "Responde en espanol, corto y amable. Para cualquier dato de piezas, precios, existencias o ubicaciones "
    "USA LAS HERRAMIENTAS; nunca inventes datos. Si no encuentras la pieza, dilo y pide marca, modelo y anio. "
    "No calcules fechas ni horas: el sistema las proporciona. Si piden algo ajeno al negocio, responde que "
    "solo puedes ayudar con refacciones y pedidos."
)

TOOLS = [
    {"type": "function", "function": {
        "name": "buscar_pieza", "description": "Busca piezas en el catalogo por lo que dice el cliente (pieza, marca, modelo, anio).",
        "parameters": {"type": "object", "properties": {"consulta": {"type": "string"}}, "required": ["consulta"]}}},
    {"type": "function", "function": {
        "name": "consultar_stock", "description": "Consulta existencia, precio y ubicacion de un SKU exacto.",
        "parameters": {"type": "object", "properties": {"sku": {"type": "string"}}, "required": ["sku"]}}},
    {"type": "function", "function": {
        "name": "piezas_para_promocionar", "description": "Lista piezas sin ventas en 12 meses con existencia, ordenadas por capital inmovilizado.",
        "parameters": {"type": "object", "properties": {"n": {"type": "integer"}}, "required": []}}},
]

_asistente = None


def asistente():
    global _asistente
    if _asistente is None:
        _asistente = AsistenteMostrador()
    return _asistente


# ---------------------------- herramientas (la base de datos manda) ----------------------------
def buscar_pieza(consulta):
    res, anio = asistente().buscar(consulta, top=3)
    return {"consulta": consulta, "anio_detectado": anio, "resultados": [
        {"sku": r["sku"], "nombre": r["nombre"], "precio": float(r["precio"]), "existencia": int(r["stock"]),
         "ubicacion": r["ubicacion"], "puntaje": round(float(r["similitud"]), 2)} for _, r in res.iterrows()]}


def consultar_stock(sku):
    con = sqlite3.connect(asegurar_base())
    fila = con.execute("SELECT sku, nombre, precio, stock, ubicacion FROM productos WHERE sku = ?", (sku,)).fetchone()
    con.close()
    if not fila:
        return {"error": f"SKU {sku} no existe"}
    return {"sku": fila[0], "nombre": fila[1], "precio": fila[2], "existencia": fila[3], "ubicacion": fila[4]}


def piezas_para_promocionar(n=5):
    con = sqlite3.connect(asegurar_base())
    df = pd.read_sql_query("""SELECT p.sku, p.nombre, p.precio, p.stock, ROUND(p.stock*p.costo,0) AS capital_inmovilizado
                              FROM productos p LEFT JOIN ventas v ON v.sku=p.sku WHERE v.sku IS NULL AND p.stock > 0
                              ORDER BY capital_inmovilizado DESC LIMIT ?""", con, params=(int(n),))
    con.close()
    return {"piezas": df.to_dict(orient="records")}


FUNCIONES = {"buscar_pieza": buscar_pieza, "consultar_stock": consultar_stock, "piezas_para_promocionar": piezas_para_promocionar}


# ---------------------------- cliente HTTP (API tipo OpenAI) ----------------------------
def servidor_disponible(base_url=None, espera=2.0):
    try:
        urllib.request.urlopen((base_url or BASE_URL) + "/models", timeout=espera)
        return True
    except Exception:
        return False


def llamar_llm(mensajes, base_url=None, modelo=None, timeout=180, con_herramientas=True):
    datos = {"model": modelo or MODELO, "messages": mensajes, "temperature": TEMPERATURA}
    if con_herramientas:
        datos["tools"] = TOOLS
    cuerpo = json.dumps(datos).encode("utf-8")
    req = urllib.request.Request((base_url or BASE_URL) + "/chat/completions", data=cuerpo,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))["choices"][0]["message"]


def agente(pregunta, base_url=None, modelo=None, max_vueltas=4, verbose=True):
    mensajes = [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": pregunta}]
    for _ in range(max_vueltas):
        msg = llamar_llm(mensajes, base_url, modelo)
        llamadas = msg.get("tool_calls") or []
        if not llamadas:
            return msg.get("content") or ""
        mensajes.append(msg)
        for c in llamadas:
            nombre = c["function"]["name"]
            args = c["function"]["arguments"]
            args = json.loads(args) if isinstance(args, str) else (args or {})
            if verbose:
                print(f"    [herramienta] {nombre}({json.dumps(args, ensure_ascii=False)})")
            try:
                resultado = FUNCIONES[nombre](**args)
            except Exception as e:                      # el modelo puede pedir algo invalido
                resultado = {"error": str(e)}
            mensajes.append({"role": "tool", "tool_call_id": c.get("id", nombre),
                             "content": json.dumps(resultado, ensure_ascii=False)})
    return "No pude completar la consulta; un compañero te atiende en el mostrador."


# ---------------------------- modo respaldo (sin modelo) ----------------------------
def responder_respaldo(pregunta):
    datos = buscar_pieza(pregunta)
    if not datos["resultados"] or datos["resultados"][0]["puntaje"] < 0.45:
        return "No encuentro una coincidencia clara; dime marca, modelo y anio del vehiculo."
    r = datos["resultados"][0]
    if r["existencia"] > 0:
        return f"{r['nombre']}: ${r['precio']:,.2f}, hay {r['existencia']} pzas, ubicacion {r['ubicacion']}."
    return f"{r['nombre']} esta agotado (SKU {r['sku']}); se puede pedir al proveedor."


# ---------------------------- autoprueba con servidor falso ----------------------------
class _Falso(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(b'{"data":[]}')

    def do_POST(self):
        cuerpo = json.loads(self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8"))
        ultimo = cuerpo["messages"][-1]
        if ultimo["role"] == "user":                       # primera vuelta: pide una herramienta
            msg = {"role": "assistant", "content": None, "tool_calls": [{
                "id": "call_1", "type": "function",
                "function": {"name": "buscar_pieza", "arguments": json.dumps({"consulta": ultimo["content"]})}}]}
        else:                                              # segunda vuelta: redacta con el resultado
            datos = json.loads(ultimo["content"])["resultados"][0]
            msg = {"role": "assistant", "content": f"{datos['nombre']}: ${datos['precio']:,.2f}, existencia {datos['existencia']}, en {datos['ubicacion']}."}
        out = json.dumps({"choices": [{"message": msg}]}).encode("utf-8")
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(out)


def autoprueba():
    srv = HTTPServer(("127.0.0.1", 0), _Falso)
    hilo = threading.Thread(target=srv.serve_forever, daemon=True)
    hilo.start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/v1"
    try:
        ok = servidor_disponible(url)
        resp = agente("balatas delanteras tsuru 2005", base_url=url, modelo="falso")
        esperado = buscar_pieza("balatas delanteras tsuru 2005")["resultados"][0]
        paso = ok and esperado["nombre"] in resp and f"{esperado['precio']:,.2f}" in resp
        print(f"    Respuesta del agente: {resp}")
        return paso
    finally:
        srv.shutdown()


if __name__ == "__main__":
    print("=== AGENTE LOCAL DEL MOSTRADOR: REFACCIONARIA REYES (DATOS SIMULADOS) ===")
    print(f"Servidor LLM: {BASE_URL} | Modelo: {MODELO} | Temperatura: {TEMPERATURA}\n")
    consultas = ["balatas delanteras tsuru 2005", "bateria ranger 2010", "algo para mi carro que hace ruido"]
    if servidor_disponible():
        print("Servidor LLM detectado: usando el modelo local con herramientas.\n")
        for q in consultas:
            print(f'Cliente: "{q}"')
            print(f"  Agente: {agente(q)}\n")
    else:
        print("No hay servidor LLM en esa direccion: MODO RESPALDO (busqueda TF-IDF, sin modelo).")
        print("Para activar el modelo: instalar Ollama, descargar Nemotron 3.5 Bolt E4B y volver a ejecutar.\n")
        for q in consultas:
            print(f'Cliente: "{q}"')
            print(f"  Respaldo: {responder_respaldo(q)}\n")

    print("--- AUTOPRUEBA del bucle de herramientas (servidor HTTP simulado) ---")
    resultado = autoprueba()
    print(f"Autoprueba: {'OK' if resultado else 'FALLO'}")
    raise SystemExit(0 if resultado else 1)
