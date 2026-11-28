"""
Subtema 2.5 - Caso 2: Trazabilidad de aguacate con blockchain e IoT en Michoacan (AvoTrace MX).
Codigo del material del profesor (modelos_de_gestion_informatica_2_24.pdf), con el formato reparado
(el PDF parte renglones y desplaza la sangria). La logica no se modifico.
"""
import hashlib
import json
import datetime

class AvoTraceBlock:
    def __init__(self, index: int, huerto_id: str, coordenadas_gps: tuple, cajas_lote: int, certificacion_forestal: bool, previous_hash: str):
        self.index = index
        self.timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
        self.huerto_id = huerto_id
        self.coordenadas_gps = coordenadas_gps
        self.cajas_lote = cajas_lote
        self.certificacion_forestal = certificacion_forestal
        self.tarifa_certificacion_usd = cajas_lote * 0.08
        self.previous_hash = previous_hash
        self.hash = self.calcular_hash()

    def calcular_hash(self) -> str:
        bloque_contenido = {
            "index": self.index,
            "timestamp": self.timestamp,
            "huerto_id": self.huerto_id,
            "gps": self.coordenadas_gps,
            "cajas": self.cajas_lote,
            "cero_deforestacion": self.certificacion_forestal,
            "fee_usd": self.tarifa_certificacion_usd,
            "prev_hash": self.previous_hash
        }
        cadena_serializada = json.dumps(bloque_contenido, sort_keys=True).encode('utf-8')
        return hashlib.sha256(cadena_serializada).hexdigest()

def certificar_lote_aguacate(huerto_id, lat, lon, cajas, libre_deforestacion, prev_hash):
    print(f"=== CERTIFICANDO LOTE DE EXPORTACIÓN: HUERTO [{huerto_id}] ===")

    if not libre_deforestacion:
        print("[ALERTA AMBIENTAL] Huerto ubicado en polígono de deforestación ilegal. RECHAZADO.")
        return None

    bloque = AvoTraceBlock(
        index=1,
        huerto_id=huerto_id,
        coordenadas_gps=(lat, lon),
        cajas_lote=cajas,
        certificacion_forestal=libre_deforestacion,
        previous_hash=prev_hash
    )

    print(f"Lote Validado Exitosamente.")
    print(f"Cajas Certificadas: {bloque.cajas_lote:,} cajas de 20 kg (Total: {bloque.cajas_lote * 20:,} kg)")
    print(f"Tarifa Cobrada por Smart Contract (AvoTrace): ${bloque.tarifa_certificacion_usd:,.2f} USD")
    print(f"Hash Criptográfico Inmutable: {bloque.hash}")
    return bloque

if __name__ == "__main__":
    genesis_hash = "0000000000000000000000000000000000000000000000000000000000000000"

    # Intento 1: Huerto legal certificado en Uruapan
    lote_valido = certificar_lote_aguacate("HUE-URUAPAN-89", 19.4180, -102.0620, 1500, True, genesis_hash)

    # Intento 2: Huerto clandestino en polígono forestal protegido
    print()
    lote_invalido = certificar_lote_aguacate("HUE-RESERVA-02", 19.5500, -101.8900, 800, False, lote_valido.hash if lote_valido else genesis_hash)
