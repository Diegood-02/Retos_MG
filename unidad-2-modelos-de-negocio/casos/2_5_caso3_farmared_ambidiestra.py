"""
Subtema 2.5 - Caso 3: Organizacion ambidiestra con cuadro de mando dual (FarmaRed MX).
Codigo del material del profesor (modelos_de_gestion_informatica_2_24.pdf), con el formato reparado
(el PDF parte renglones y desplaza la sangria). La logica no se modifico.
"""
import pandas as pd

def evaluar_organizacion_ambidiestra():
    print("=== CUADRO DE MANDO INTEGRAL AMBIDIESTRO: FARMARED MX ===")

    # 1. Datos del Brazo de Explotación (140 Farmacias de Barrio Físicas)
    tiendas_fisicas = 140
    ventas_promedio_tienda_mes = 380000.0 # MXN
    margen_neto_fisico_pct = 0.085

    ingreso_total_fisico = tiendas_fisicas * ventas_promedio_tienda_mes
    utilidad_neta_fisica = ingreso_total_fisico * margen_neto_fisico_pct

    # 2. Datos del Brazo de Exploración (Suscripción Digital Pacientes Crónicos)
    pacientes_suscritos = 18500
    ticket_mensual_suscripcion = 850.0 # MXN por paciente crónico (pastillero + monitoreo IA)
    margen_bruto_digital_pct = 0.42
    cac_promedio_digital = 1200.0 # MXN
    churn_mensual_digital_pct = 0.015

    ingreso_mensual_digital = pacientes_suscritos * ticket_mensual_suscripcion
    utilidad_bruta_digital = ingreso_mensual_digital * margen_bruto_digital_pct
    gastos_operativos_tech = 2800000.0 # Nube, ingenieros de software, soporte
    utilidad_neta_digital = utilidad_bruta_digital - gastos_operativos_tech

    ltv_paciente = (ticket_mensual_suscripcion * margen_bruto_digital_pct) / churn_mensual_digital_pct
    ratio_ltv_cac = ltv_paciente / cac_promedio_digital

    # Resumen Ejecutivo Consolidado
    df_metricas = pd.DataFrame({
        "Unidad_Organizacional": ["Brazo de Explotación (Farmacias Físicas)", "Brazo de Exploración (Salud Digital)"],
        "Propósito_Estratégico": ["Maximizar flujo de caja y eficiencia operativa", "Capturar el mercado futuro de salud recurrente"],
        "Ingresos_Mensuales_MXN": [f"${ingreso_total_fisico:,.2f}", f"${ingreso_mensual_digital:,.2f}"],
        "Utilidad_Neta_Mes_MXN": [f"${utilidad_neta_fisica:,.2f}", f"${utilidad_neta_digital:,.2f}"],
        "Métrica_Clave_Gobierno": ["Margen Neto: 8.5% | Control Presupuestal", f"LTV/CAC: {ratio_ltv_cac:.1f}x | Churn: {churn_mensual_digital_pct*100:.1f}%"],
        "Salud_Estratégica": ["MADURO (GENERADOR DE EFECTIVO)", "CRECIMIENTO EXPONENCIAL VIABLE"]
    })

    print(df_metricas.to_string(index=False))

    print(f"\nFlujo de Caja Total Consolidado al Mes: ${(utilidad_neta_fisica + utilidad_neta_digital):,.2f} MXN")

if __name__ == "__main__":
    evaluar_organizacion_ambidiestra()
