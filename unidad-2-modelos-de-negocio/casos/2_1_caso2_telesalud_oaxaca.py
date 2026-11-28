"""
Subtema 2.1 - Caso 2: Plataforma de salud digital con subsidio cruzado (TeleSalud Oaxaca).
Codigo del material del profesor (modelos_de_gestion_informatica_2_24.pdf), con el formato reparado
(el PDF parte renglones y desplaza la sangria). La logica no se modifico.
"""
import pandas as pd

class CrossSubsidizedBusinessModel:
    def __init__(self, suscripcion_b2b_mensual: float, margen_bruto_b2b: float, costo_operativo_kiosco_rural: float):
        self.suscripcion_b2b = suscripcion_b2b_mensual
        self.margen_b2b = margen_bruto_b2b
        self.costo_kiosco = costo_operativo_kiosco_rural

    def simular_sostenibilidad(self, max_clientes_b2b: int = 50, pct_subsidio_social: float = 0.20):
        datos = []
        for n_b2b in range(5, max_clientes_b2b + 1, 5):
            ingresos_totales = n_b2b * self.suscripcion_b2b
            utilidad_bruta = ingresos_totales * self.margen_b2b
            fondo_disponible_rural = utilidad_bruta * pct_subsidio_social
            utilidad_neta_retenida = utilidad_bruta * (1 - pct_subsidio_social)

            kioscos_sostenibles = int(fondo_disponible_rural // self.costo_kiosco)
            consultas_rurales_mes = kioscos_sostenibles * 300 # Capacidad de 300 consultas al mes por kiosco

            datos.append({
                "Clientes_B2B": n_b2b,
                "Ingreso_B2B_USD": ingresos_totales,
                "Fondo_Social_USD": fondo_disponible_rural,
                "Kioscos_Financiados": kioscos_sostenibles,
                "Consultas_Gratuitas_Mes": consultas_rurales_mes,
                "Utilidad_Retenida_USD": utilidad_neta_retenida
            })

        return pd.DataFrame(datos)

if __name__ == "__main__":
    # Simulación para TeleSalud Oaxaca
    # Suscripción corporativa: $600 USD/mes, Margen Bruto: 80%, Costo Kiosco Rural: $350 USD/mes
    modelo = CrossSubsidizedBusinessModel(
        suscripcion_b2b_mensual=600.0,
        margen_bruto_b2b=0.80,
        costo_operativo_kiosco_rural=350.0
    )

    df_proyeccion = modelo.simular_sostenibilidad(max_clientes_b2b=40, pct_subsidio_social=0.25)
    print("=== MODELADO DE SOSTENIBILIDAD FINANCIERA: TELESALUD OAXACA ===")
    print(df_proyeccion.to_string(index=False))
