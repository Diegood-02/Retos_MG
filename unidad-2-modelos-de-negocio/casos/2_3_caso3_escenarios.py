"""
Subtema 2.3 - Caso 3: Escenarios prospectivos para blindar una logistica urbana (Ecologistica CDMX).
Codigo del material del profesor (modelos_de_gestion_informatica_2_24.pdf), con el formato reparado
(el PDF parte renglones y desplaza la sangria). La logica no se modifico.
"""
import numpy as np
import pandas as pd

np.random.seed(42)

def simular_escenarios_logisticos(n_dias_operativos=365):
    print("=== SIMULACIÓN PROSPECTIVA DE RESILIENCIA OPERATIVA: ECOLOGÍSTICA CDMX ===")

    # Probabilidad diaria de Contingencia Ambiental Fase 1 en CDMX (histórico: ~25 días al año = ~6.8%)
    prob_contingencia_diaria = 0.07
    dias_contingencia = np.random.binomial(n=1, p=prob_contingencia_diaria, size=n_dias_operativos)

    paquetes_diarios_promedio = 8500
    tarifa_por_paquete_mxn = 45.0
    costo_operativo_normal_diario = 180 * 1200.0 # 180 camionetas a $1,200 MXN/día (combustible, operador)

    # 1. Modelo Tradicional (180 Camionetas Diésel sin Micro-Hubs)
    # En día de contingencia, se detiene el 40% de la flota. Paquetes no entregados generan penalización de $60 MXN
    ingresos_trad = []
    costos_trad = []
    penalizaciones_trad = []

    for c in dias_contingencia:
        if c == 1:
            capacidad = 0.60
            paquetes_entregados = paquetes_diarios_promedio * capacidad
            paquetes_fallados = paquetes_diarios_promedio * (1 - capacidad)
            penalizacion = paquetes_fallados * 60.0
            costo = costo_operativo_normal_diario * 0.85 # Menos combustible, pero nómina fija
        else:
            paquetes_entregados = paquetes_diarios_promedio
            penalizacion = 0.0
            costo = costo_operativo_normal_diario

        ingresos_trad.append(paquetes_entregados * tarifa_por_paquete_mxn)
        costos_trad.append(costo)
        penalizaciones_trad.append(penalizacion)

    utilidad_tradicional = np.sum(ingresos_trad) - np.sum(costos_trad) - np.sum(penalizaciones_trad)

    # 2. Modelo Resiliente Multimodal IA (100 Camionetas + 80 Cargo E-Bikes en Micro-Hubs)
    # Las Cargo E-Bikes operan al 100% en contingencia. El ruteo IA minimiza la afectación al 5%
    ingresos_resiliente = []
    costos_resiliente = []
    penalizaciones_resiliente = []
    costo_operativo_resiliente_diario = (100 * 1200.0) + (80 * 650.0) + 15000.0 # Incluye renta de micro-hubs

    for c in dias_contingencia:
        if c == 1:
            capacidad = 0.95 # Solo 5% de afectación
            paquetes_entregados = paquetes_diarios_promedio * capacidad
            paquetes_fallados = paquetes_diarios_promedio * (1 - capacidad)
            penalizacion = paquetes_fallados * 60.0
        else:
            paquetes_entregados = paquetes_diarios_promedio
            penalizacion = 0.0

        ingresos_resiliente.append(paquetes_entregados * tarifa_por_paquete_mxn)

        costos_resiliente.append(costo_operativo_resiliente_diario)
        penalizaciones_resiliente.append(penalizacion)

    utilidad_resiliente = np.sum(ingresos_resiliente) - np.sum(costos_resiliente) - np.sum(penalizaciones_resiliente)

    print(f"Días de Contingencia Ambiental Simulados en el Año: {np.sum(dias_contingencia)} días")
    print("\n--- COMPARATIVA FINANCIERA ANUAL (MXN) ---")
    print(f"Modelo Tradicional Diésel:")
    print(f" - Ingresos Brutos: ${np.sum(ingresos_trad):,.2f}")
    print(f" - Penalizaciones SLAs: ${np.sum(penalizaciones_trad):,.2f}")
    print(f" - Utilidad Neta Anual: ${utilidad_tradicional:,.2f}")

    print(f"\nModelo Resiliente Multimodal con IA:")
    print(f" - Ingresos Brutos: ${np.sum(ingresos_resiliente):,.2f}")
    print(f" - Penalizaciones SLAs: ${np.sum(penalizaciones_resiliente):,.2f}")
    print(f" - Utilidad Neta Anual: ${utilidad_resiliente:,.2f}")

    beneficio_resiliencia = utilidad_resiliente - utilidad_tradicional
    print(f"\nBeneficio Económico del Modelo Resiliente: +${beneficio_resiliencia:,.2f} MXN")

if __name__ == "__main__":
    simular_escenarios_logisticos()
