"""
Subtema 2.5 - Reto 2: Cadena de custodia criptografica (smart contract simulado) para una
exportadora de mango ataulfo en Chiapas.

Cada etapa de la cadena es un bloque cuyo hash SHA-256 incluye el hash del bloque anterior,
lo que vuelve inmutable el historial: coordenadas del huerto, temperaturas del transporte
refrigerado y certificacion en aduana. El "contrato" libera una microtarifa por tonelada
certificada solo si la cadena de frio y la geocerca del huerto se cumplen.

Parametros (supuestos de simulacion): rango de frio 10-13 C, 1 lectura fuera de rango
tolerada, microtarifa 3.50 USD por tonelada, geocerca de la region del Soconusco, Chiapas.
Limite conocido ("oraculo sucio"): el hash garantiza que el dato no cambie DESPUES de
registrarse, pero no que el dato original sea verdadero (sensor o captura manipulados).

Uso:  python 2_5_reto2_trazabilidad_mango.py
"""
import hashlib
import json

MICROTARIFA_USD_TON = 3.50
RANGO_FRIO_C = (10.0, 13.0)
EXCURSIONES_TOLERADAS = 1
GEOCERCA = {"lat": (14.4, 16.2), "lon": (-93.6, -91.8)}      # caja aproximada del Soconusco (supuesto)


def hash_bloque(contenido):
    canon = json.dumps(contenido, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()


class CadenaCustodia:
    def __init__(self, lote):
        self.lote = lote
        self.bloques = []

    def agregar(self, etapa, timestamp, datos):
        previo = self.bloques[-1]["hash"] if self.bloques else "0" * 64
        contenido = {"indice": len(self.bloques), "lote": self.lote, "etapa": etapa,
                     "timestamp": timestamp, "datos": datos, "hash_previo": previo}
        self.bloques.append({**contenido, "hash": hash_bloque(contenido)})

    def verificar(self):
        previo = "0" * 64
        for b in self.bloques:
            contenido = {k: v for k, v in b.items() if k != "hash"}
            if b["hash_previo"] != previo or hash_bloque(contenido) != b["hash"]:
                return False, b["indice"]
            previo = b["hash"]
        return True, None

    def liquidar(self):
        """Smart contract simulado: libera la microtarifa solo si se cumplen las condiciones."""
        ok, malo = self.verificar()
        if not ok:
            return {"estatus": "RECHAZADO", "motivo": f"cadena alterada en el bloque {malo}", "pago_usd": 0.0}
        cosecha = next(b for b in self.bloques if b["etapa"] == "COSECHA")["datos"]
        transporte = next(b for b in self.bloques if b["etapa"] == "TRANSPORTE_REFRIGERADO")["datos"]
        aduana = next(b for b in self.bloques if b["etapa"] == "ADUANA")["datos"]
        if not (GEOCERCA["lat"][0] <= cosecha["lat"] <= GEOCERCA["lat"][1]
                and GEOCERCA["lon"][0] <= cosecha["lon"] <= GEOCERCA["lon"][1]):
            return {"estatus": "RECHAZADO", "motivo": "huerto fuera de la geocerca autorizada", "pago_usd": 0.0}
        fuera = [t for t in transporte["temperaturas_c"] if not RANGO_FRIO_C[0] <= t <= RANGO_FRIO_C[1]]
        if len(fuera) > EXCURSIONES_TOLERADAS:
            return {"estatus": "RETENIDO", "motivo": f"ruptura de cadena de frio: {len(fuera)} lecturas fuera de {RANGO_FRIO_C}", "pago_usd": 0.0}
        pago = aduana["toneladas_certificadas"] * MICROTARIFA_USD_TON
        return {"estatus": "LIQUIDADO", "motivo": "cadena integra, frio y geocerca conformes", "pago_usd": round(pago, 2)}


def construir_lote(lote, huerto, lat, lon, toneladas, temperaturas):
    c = CadenaCustodia(lote)
    c.agregar("COSECHA", "2026-11-03T06:30:00Z", {"huerto": huerto, "lat": lat, "lon": lon, "toneladas": toneladas})
    c.agregar("EMPAQUE", "2026-11-03T11:00:00Z", {"cajas_4_5kg": int(toneladas * 1000 / 4.5), "planta": "Empacadora Tapachula"})
    c.agregar("TRANSPORTE_REFRIGERADO", "2026-11-04T05:00:00Z", {"unidad": "TR-014", "temperaturas_c": temperaturas})
    c.agregar("ADUANA", "2026-11-05T14:20:00Z", {"aduana": "Ciudad Hidalgo", "toneladas_certificadas": toneladas, "folio": f"ADU-{lote}"})
    return c


def imprimir(c, titulo):
    print(f"\n=== {titulo} ===")
    for b in c.bloques:
        print(f"[{b['indice']}] {b['etapa']:<22} hash={b['hash'][:16]}...  previo={b['hash_previo'][:8]}...")
    ok, malo = c.verificar()
    print(f"Integridad de la cadena: {'VALIDA' if ok else f'ALTERADA en bloque {malo}'}")
    r = c.liquidar()
    print(f"Contrato: {r['estatus']} | {r['motivo']} | Pago: ${r['pago_usd']:,.2f} USD")


if __name__ == "__main__":
    print("=== TRAZABILIDAD CRIPTOGRAFICA: MANGO ATAULFO (CHIAPAS) ===")
    lote1 = construir_lote("L-0001", "Huerto El Soconusco", 14.9100, -92.2600, 18.0, [11.2, 11.0, 11.5, 12.1, 11.8, 11.4])
    imprimir(lote1, "LOTE L-0001: cadena de frio correcta")

    lote2 = construir_lote("L-0002", "Huerto Los Mangos", 15.0200, -92.1000, 18.0, [11.0, 14.8, 15.6, 12.0, 14.2, 11.5])
    imprimir(lote2, "LOTE L-0002: ruptura de cadena de frio")

    lote3 = construir_lote("L-0003", "Huerto Fantasma", 19.4300, -99.1300, 18.0, [11.0, 11.2, 11.1, 11.0, 11.3, 11.2])
    imprimir(lote3, "LOTE L-0003: coordenadas fuera de la region autorizada")

    print("\n=== PRUEBA DE MANIPULACION (tampering) ===")
    lote1.bloques[2]["datos"]["temperaturas_c"][1] = 12.0       # alguien 'maquilla' una lectura despues del hecho
    ok, malo = lote1.verificar()
    print(f"Se alteró una temperatura del lote L-0001 -> integridad: {'VALIDA' if ok else f'ALTERADA (primer bloque invalido: {malo})'}")
    print(f"Contrato tras la alteracion: {lote1.liquidar()}")
