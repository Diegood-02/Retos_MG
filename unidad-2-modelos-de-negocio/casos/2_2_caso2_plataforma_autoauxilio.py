"""
Subtema 2.2 - Caso 2: Plataforma multilateral con efectos de red y tarifas (AutoAuxilio MX).
Codigo del material del profesor (modelos_de_gestion_informatica_2_24.pdf), con el formato reparado
(el PDF parte renglones y desplaza la sangria). La logica no se modifico.
"""
import math
import datetime

class MultiSidedDispatchEngine:
    def __init__(self, tarifa_base_mxn: float = 450.0, costo_km_mxn: float = 35.0, take_rate_pct: float = 0.15):
        self.tarifa_base = tarifa_base_mxn
        self.costo_km = costo_km_mxn
        self.take_rate = take_rate_pct

    def calcular_tarifa_y_despachar(self, ubicacion_usuario: tuple, lista_gruas_disponibles: list, es_nocturno: bool = False) -> dict:
        mejor_grua = None
        menor_tiempo_arribo = float('inf')
        distancia_optima_km = 0.0

        for grua in lista_gruas_disponibles:
            if not grua.get("activa", False):
                continue

            # Cálculo de distancia euclidiana aproximada en kilómetros

            dx = (ubicacion_usuario[0] - grua["lat"]) * 111.0
            dy = (ubicacion_usuario[1] - grua["lon"]) * 111.0 * math.cos(math.radians(ubicacion_usuario[0]))
            distancia_km = math.sqrt(dx**2 + dy**2)

            # Estimación de tiempo de arribo (considerando velocidad media de grúa de 60 km/h)
            tiempo_minutos = (distancia_km / 60.0) * 60.0

            if tiempo_minutos < menor_tiempo_arribo:
                menor_tiempo_arribo = tiempo_minutos
                mejor_grua = grua
                distancia_optima_km = distancia_km

        if not mejor_grua:
            return {"error": "No hay unidades de auxilio disponibles en este tramo carretero."}

        # Multiplicador dinámico de seguridad (Surge Multiplier)
        multiplicador = 1.35 if es_nocturno else 1.0

        tarifa_total = (self.tarifa_base + (distancia_optima_km * self.costo_km)) * multiplicador
        ingreso_plataforma = tarifa_total * self.take_rate
        pago_operador_grua = tarifa_total - ingreso_plataforma

        return {
            "grua_asignada_id": mejor_grua["id"],
            "operador_nombre": mejor_grua["nombre"],
            "distancia_km": round(distancia_optima_km, 2),
            "tiempo_arribo_estimado_min": round(menor_tiempo_arribo, 1),
            "tarifa_total_usuario_mxn": round(tarifa_total, 2),
            "pago_operador_mxn": round(pago_operador_grua, 2),
            "comision_plataforma_mxn": round(ingreso_plataforma, 2),
            "es_tarifa_nocturna": es_nocturno
        }

if __name__ == "__main__":
    print("=== MOTOR DE DESPACHO Y TARIFICACIÓN: AUTOAUXILIO MX ===")
    motor = MultiSidedDispatchEngine()

    coordenadas_conductor_varado = (19.3520, -98.9800) # Autopista México-Puebla km 32

    gruas_registradas = [
        {"id": "GRUA-101", "nombre": "Grúas y Talleres Los Reyes", "lat": 19.3600, "lon": -98.9700, "activa": True},
        {"id": "GRUA-202", "nombre": "Auxilio Carretero Chalco", "lat": 19.2600, "lon": -98.8900, "activa": True},
        {"id": "GRUA-303", "nombre": "Mecánica Móvil Ixtapaluca", "lat": 19.3100, "lon": -98.8800, "activa": False}
    ]

    despacho = motor.calcular_tarifa_y_despachar(coordenadas_conductor_varado,  gruas_registradas, es_nocturno=True)
    print(f"Unidad Despachada: {despacho['operador_nombre']} (ID: {despacho['grua_asignada_id']})")

    print(f"Distancia: {despacho['distancia_km']} km | Tiempo de Arribo: {despacho['tiempo_arribo_estimado_min']} minutos")
    print(f"Tarifa Total al Usuario: ${despacho['tarifa_total_usuario_mxn']} MXN")
    print(f"Pago al Mecánico/Grúa: ${despacho['pago_operador_mxn']} MXN")
    print(f"Comisión AutoAuxilio MX (15%): ${despacho['comision_plataforma_mxn']} MXN")
