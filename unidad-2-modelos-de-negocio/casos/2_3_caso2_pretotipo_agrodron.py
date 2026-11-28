"""
Subtema 2.3 - Caso 2: Pretotipado y prueba de humo con significancia estadistica (AgroDron MX).
Codigo del material del profesor (modelos_de_gestion_informatica_2_24.pdf), con el formato reparado
(el PDF parte renglones y desplaza la sangria). La logica no se modifico.
"""
import numpy as np
import scipy.stats as stats

def analizar_smoke_test(visitantes_totales: int, clics_boton_contratar: int, formularios_completados: int, depositos_garantia_reales: int, presupuesto_ads_mxn: float):
    print("=== ANÁLISIS ESTADÍSTICO DE EXPERIMENTO DE PRETOTIPADO: AGRODRON MX ===")

    tasa_interes_bruto = (clics_boton_contratar / visitantes_totales) * 100
    tasa_registro_parcela = (formularios_completados / visitantes_totales) * 100
    tasa_conversion_pago_real = (depositos_garantia_reales / visitantes_totales) * 100
    costo_por_cliente_validado_mxn = presupuesto_ads_mxn / depositos_garantia_reales if depositos_garantia_reales > 0 else float('inf')

    # Prueba de Hipótesis: ¿La tasa de conversión real es estadísticamente superior al umbral mínimo de viabilidad (1.0%)?
    umbral_minimo_pct = 0.010
    conversiones_esperadas_umbral = visitantes_totales * umbral_minimo_pct

    # Tabla de contingencia observada vs esperada
    observados = [depositos_garantia_reales, visitantes_totales - depositos_garantia_reales]
    esperados = [conversiones_esperadas_umbral, visitantes_totales - conversiones_esperadas_umbral]

    chi2_stat, p_valor = stats.chisquare(f_obs=observados, f_exp=esperados)

    print(f"Total de Agricultores que Visitaron la Página: {visitantes_totales:,}")
    print(f"Clics en Contratar: {clics_boton_contratar:,} ({tasa_interes_bruto:.1f}%)")
    print(f"Parcelas Registradas: {formularios_completados:,} ({tasa_registro_parcela:.1f}%)")
    print(f"Depósitos de $500 MXN en Garantía Recibidos: {depositos_garantia_reales:,} ({tasa_conversion_pago_real:.2f}%)")
    print(f"Costo Publicitario por Cliente Validado: ${costo_por_cliente_validado_mxn:.2f} MXN")
    print(f"\nPrueba Chi-Cuadrado de Significancia (p-valor): {p_valor:.4e}")

    if p_valor < 0.05 and depositos_garantia_reales > conversiones_esperadas_umbral:
        veredicto = "HIPÓTESIS DE NEGOCIO VALIDADA CON RIGOR CIENTÍFICO. PROCEDER CON LEASING GRADUAL."
    else:
        veredicto = "HIPÓTESIS REFUTADA. NO COMPRAR DRONES; PIVOTAR PROPUESTA DE VALOR."

    print(f"Veredicto del Experimento: {veredicto}")
    return veredicto

if __name__ == "__main__":
    analizar_smoke_test(
        visitantes_totales=2800,
        clics_boton_contratar=310,
        formularios_completados=120,
        depositos_garantia_reales=48,
        presupuesto_ads_mxn=4000.0
    )
