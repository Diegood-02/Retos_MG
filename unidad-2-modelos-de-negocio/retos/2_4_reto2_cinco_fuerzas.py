"""
Subtema 2.4 - Reto 2: Evaluacion cuantitativa de las Cinco Fuerzas de Porter para una
empresa de software como servicio (SaaS) en Mexico.

Cada fuerza se mide con reactivos calificados de 1 a 10 (10 = mayor presion competitiva
sobre la empresa). Se pondera cada fuerza, se obtiene la intensidad global y el Indice de
Atractividad Estructural (IAE, 0-100) de la industria, con recomendaciones automaticas.

Las calificaciones son un DIAGNOSTICO DE EJEMPLO: se deben reemplazar con las del caso real.

Uso:  python 2_4_reto2_cinco_fuerzas.py
"""
import pandas as pd

FUERZAS = {
    "Rivalidad entre competidores": {"peso": 0.25, "reactivos": {
        "Numero de competidores directos (CRM/ERP locales y globales)": 8,
        "Crecimiento lento del mercado": 4,
        "Diferenciacion baja entre productos": 7,
        "Guerra de precios y descuentos": 8}},
    "Amenaza de nuevos entrantes": {"peso": 0.20, "reactivos": {
        "Barreras de capital bajas (nube y no-code)": 8,
        "Acceso a canales de distribucion": 6,
        "Efectos de red o costos de cambio": 5,
        "Marcas globales entrando a Mexico": 7}},
    "Amenaza de sustitutos": {"peso": 0.15, "reactivos": {
        "Hojas de calculo y herramientas gratuitas": 8,
        "Desarrollo interno (build vs buy)": 5,
        "Asistentes de IA generativa que reemplazan modulos": 6}},
    "Poder de negociacion de clientes": {"peso": 0.20, "reactivos": {
        "Costo de cambiar de proveedor bajo": 7,
        "Clientes concentrados (pocas cuentas grandes)": 5,
        "Sensibilidad al precio de las PyMEs": 9,
        "Informacion de precios transparente": 7}},
    "Poder de negociacion de proveedores": {"peso": 0.20, "reactivos": {
        "Dependencia de pocos proveedores de nube": 7,
        "Costo de migracion entre nubes": 6,
        "Dependencia de APIs de terceros (pagos, facturacion SAT)": 6,
        "Escasez de talento tecnico": 7}},
}

RECOMENDACIONES = {
    "Rivalidad entre competidores": ("Evitar la guerra de precios: nicho vertical, bundles y contratos anuales.", "Monitorear precios de la competencia trimestralmente."),
    "Amenaza de nuevos entrantes": ("Construir barreras: integraciones propias, datos del cliente y marca local.", "Vigilar el surgimiento de entrantes."),
    "Amenaza de sustitutos": ("Demostrar valor frente a la hoja de calculo: ROI medible y onboarding guiado.", "Mantener la hoja de ruta de producto actualizada."),
    "Poder de negociacion de clientes": ("Subir costos de cambio: integraciones, historial de datos y capacitacion.", "Revisar el churn mensual por segmento."),
    "Poder de negociacion de proveedores": ("Arquitectura portable (contenedores) y compromiso de nube con descuento.", "Documentar el plan de salida de proveedores criticos."),
}


def nivel(valor):
    return "ALTA" if valor >= 7 else "MEDIA" if valor >= 4 else "BAJA"


if __name__ == "__main__":
    print("=== CINCO FUERZAS DE PORTER (SaaS EN MEXICO): ANALISIS CUANTITATIVO ===")
    filas, intensidad_global = [], 0.0
    for fuerza, d in FUERZAS.items():
        prom = sum(d["reactivos"].values()) / len(d["reactivos"])
        intensidad_global += d["peso"] * prom
        filas.append({"Fuerza": fuerza, "Peso": f"{d['peso']:.0%}", "Reactivos": len(d["reactivos"]),
                      "Intensidad_1a10": round(prom, 2), "Nivel": nivel(prom),
                      "Aporte_ponderado": round(d["peso"] * prom, 2)})
    df = pd.DataFrame(filas)
    print(df.to_string(index=False))

    iae = (10 - intensidad_global) / 9 * 100          # 0 (industria hostil) a 100 (muy atractiva)
    clasif = "ATRACTIVA" if iae >= 60 else "MODERADA" if iae >= 40 else "POCO ATRACTIVA"
    print(f"\nIntensidad competitiva global: {intensidad_global:.2f} / 10")
    print(f"INDICE DE ATRACTIVIDAD ESTRUCTURAL (IAE): {iae:.1f} / 100 -> Industria {clasif}")

    print("\n--- RECOMENDACIONES DIRECTIVAS AUTOMATIZADAS ---")
    for _, fila in df.sort_values("Intensidad_1a10", ascending=False).iterrows():
        alta, baja = RECOMENDACIONES[fila["Fuerza"]]
        print(f"[{fila['Nivel']}] {fila['Fuerza']} ({fila['Intensidad_1a10']}): {alta if fila['Nivel'] != 'BAJA' else baja}")
    print("\nCalificaciones de ejemplo; sustituir por las del caso real.")
