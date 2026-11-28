"""
Subtema 2.4 - Caso 2: Cinco Fuerzas de Porter y rediseno estrategico ante amenaza (LexiTech MX).
Codigo del material del profesor (modelos_de_gestion_informatica_2_24.pdf), con el formato reparado
(el PDF parte renglones y desplaza la sangria). La logica no se modifico.
"""
import pandas as pd

def comparar_modelos_estrategicos(palabras_anuales: int = 1500000, num_patentes_anuales: int = 75):
    print("=== MODELADO DE TRANSFORMACIÓN ESTRATÉGICA: LEXITECH MX ===")

    # 1. Modelo Tradicional (Cobro por Palabra - Humano Puro)
    tarifa_palabra_trad = 1.80
    costo_traductor_palabra = 1.10
    ingresos_trad = palabras_anuales * tarifa_palabra_trad
    costos_directos_trad = palabras_anuales * costo_traductor_palabra
    gastos_fijos_trad = 600000.0
    utilidad_trad = ingresos_trad - costos_directos_trad - gastos_fijos_trad
    margen_neto_trad = (utilidad_trad / ingresos_trad) * 100

    # 2. Modelo en Guerra de Precios (Competencia Forzada sin Diferenciación)
    tarifa_palabra_guerra = 0.60
    ingresos_guerra = palabras_anuales * tarifa_palabra_guerra

    utilidad_guerra = ingresos_guerra - costos_directos_trad - gastos_fijos_trad

    # 3. Modelo Rediseñado: Certificación Jurídica con Pipeline IA Human-in-the-Loop
    # Se cobra tarifa plana por patente certificada ($45,000 MXN)
    tarifa_certificacion_patente = 45000.0
    costo_tokens_ia_por_patente = 120.0 # Llamadas API a modelos avanzados
    horas_revision_experta = 6.0 # Reducción del 70% en tiempo humano gracias a IA
    costo_hora_perito = 800.0
    costo_poliza_seguro_patente = 2500.0

    ingresos_nuevo = num_patentes_anuales * tarifa_certificacion_patente
    costo_unitario_nuevo = costo_tokens_ia_por_patente + (horas_revision_experta * costo_hora_perito) + costo_poliza_seguro_patente
    costos_directos_nuevo = num_patentes_anuales * costo_unitario_nuevo
    gastos_fijos_nuevo = 650000.0 # Incluye suscripciones de software y servidores
    utilidad_nuevo = ingresos_nuevo - costos_directos_nuevo - gastos_fijos_nuevo
    margen_neto_nuevo = (utilidad_nuevo / ingresos_nuevo) * 100

    df_comparativa = pd.DataFrame({
        "Escenario": ["Modelo Tradicional (Pre-IA)", "Guerra de Precios (Océano Rojo)", "Certificación Jurídica con IA (Océano Azul)"],
        "Ingresos_Totales_MXN": [ingresos_trad, ingresos_guerra, ingresos_nuevo],
        "Costos_Operativos_MXN": [costos_directos_trad + gastos_fijos_trad, costos_directos_trad + gastos_fijos_trad, costos_directos_nuevo + gastos_fijos_nuevo],
        "Utilidad_Neta_MXN": [utilidad_trad, utilidad_guerra, utilidad_nuevo],
        "Margen_Neto_Pct": [f"{margen_neto_trad:.1f}%", f"{(utilidad_guerra/ingresos_guerra*100):.1f}%", f"{margen_neto_nuevo:.1f}%"],
        "Estatus_Estratégico": ["VULNERABLE A SUSTITUTOS", "QUIEBRA INMINENTE", "RENTABLE Y SOSTENIBLE"]
    })

    print(df_comparativa.to_string(index=False))

if __name__ == "__main__":
    comparar_modelos_estrategicos()
