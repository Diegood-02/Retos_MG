"""
Subtema 2.2 - Caso 3: Modelo Open Core y freemium con agentes autonomos (EscudoSec).
Codigo del material del profesor (modelos_de_gestion_informatica_2_24.pdf), con el formato reparado
(el PDF parte renglones y desplaza la sangria). La logica no se modifico.
"""
import pandas as pd

class OpenCoreBusinessModelSimulator:
    def __init__(self, costo_servidor_por_usuario_libre_anual: float = 0.80, precio_licencia_enterprise_anual: float = 24000.0, costo_soporte_enterprise_anual: float = 4000.0):
        self.costo_libre = costo_servidor_por_usuario_libre_anual
        self.precio_enterprise = precio_licencia_enterprise_anual
        self.costo_enterprise = costo_soporte_enterprise_anual

    def simular_embudo(self, descargas_comunidad: int, tasa_conversion_pct: float, costo_fijo_desarrollo_anual: float = 180000.0) -> dict:
        clientes_enterprise = int(descargas_comunidad * (tasa_conversion_pct / 100.0))
        usuarios_libres = descargas_comunidad - clientes_enterprise

        ingresos_enterprise = clientes_enterprise * self.precio_enterprise
        costo_comunidad_libre = usuarios_libres * self.costo_libre
        costo_atencion_enterprise = clientes_enterprise * self.costo_enterprise
        costo_total = costo_comunidad_libre + costo_atencion_enterprise + costo_fijo_desarrollo_anual

        utilidad_operativa = ingresos_enterprise - costo_total
        margen_operativo_pct = (utilidad_operativa / ingresos_enterprise * 100.0) if ingresos_enterprise > 0 else 0.0

        return {
            "Descargas_Comunidad_Libre": descargas_comunidad,
            "Tasa_Conversion": f"{tasa_conversion_pct:.2f}%",
            "Clientes_Enterprise_Adquiridos": clientes_enterprise,
            "Ingresos_Totales_ARR_USD": round(ingresos_enterprise, 2),
            "Costo_Infraestructura_Libre_USD": round(costo_comunidad_libre, 2),
            "Costos_Totales_Operacion_USD": round(costo_total, 2),
            "Utilidad_Operativa_Neta_USD": round(utilidad_operativa, 2),
            "Margen_Operativo": f"{margen_operativo_pct:.1f}%",
            "Punto_Equilibrio": "ALCANZADO (RENTABLE)" if utilidad_operativa > 0 else "DEFICITARIO"
        }

if __name__ == "__main__":
    print("=== MODELADO DE VIABILIDAD OPEN CORE / FREEMIUM: ESCUDOSEC ===")
    simulador = OpenCoreBusinessModelSimulator(
        costo_servidor_por_usuario_libre_anual=0.50,
        precio_licencia_enterprise_anual=25000.0,
        costo_soporte_enterprise_anual=3500.0
    )

    # Evaluación ante distintos volúmenes de comunidad y tasas de conversión
    escenarios = [
        (10000, 0.10), # 10k descargas, 0.10% conversión (10 clientes)
        (25000, 0.15), # 25k descargas, 0.15% conversión (37 clientes)
        (50000, 0.20), # 50k descargas, 0.20% conversión (100 clientes)
    ]

    for vol, conv in escenarios:
        res = simulador.simular_embudo(vol, conv, costo_fijo_desarrollo_anual=200000.0)
        print(f"\nEscenario: {vol:,} descargas comunitarias con conversión de {conv}%:")
        for k, v in res.items():
            print(f" • {k}: {v}")
