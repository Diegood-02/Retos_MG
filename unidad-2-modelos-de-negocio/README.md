# Unidad II: Modelos de Negocio (UPIICSA, Modelos de Gestión Informática)

Caso integrador: **Refaccionaria Reyes**, refaccionaria con reparto a talleres y público en Cerro de la Estrella, Iztapalapa (CDMX). El negocio hoy no registra entradas, salidas, ventas ni merma, así que **todos los datos de los scripts del integrador son simulados** y los supuestos financieros están marcados como tales.

## Estructura

- `integrador_refaccionaria_reyes/`: 5 scripts del proyecto integrador (base de datos, unit economics, ABC-XYZ, asistente de búsqueda local, ruta de reparto).
- `retos/`: 7 retos del profesor que piden código (los demás retos se resuelven a mano).
- `casos/`: 15 scripts de los casos de estudio del material del profesor (formato reparado, lógica intacta).
- `salidas/`: salida de cada script (`run_all.py`), gráficas y CSV.
- `capturas/`: capturas de pantalla para la entrega.

## Cómo correr

```bash
uv venv
uv pip install -r requirements.txt
python run_all.py            # todo
python run_all.py --solo retos
python run_all.py --lista
```

Cada script también corre solo, por ejemplo `python retos/2_1_reto2_viabilidad_saas.py`.

## Qué capturar

### Integrador (Refaccionaria Reyes)

| Subtema | Script | Comando | Captura sugerida |
|---|---|---|---|
| 2.1 | `integrador_refaccionaria_reyes/i0_base_datos_inventario.py` | `python integrador_refaccionaria_reyes/i0_base_datos_inventario.py` | Terminal completa: conteo de tablas, Q2 (stock muerto) y Q3 (top 10). |
| 2.1 | `integrador_refaccionaria_reyes/i1_unit_economics_refaccionaria_reyes.py` | `python integrador_refaccionaria_reyes/i1_unit_economics_refaccionaria_reyes.py` | Tabla de unit economics As-Is vs To-Be y tabla de retorno (3 escenarios). |
| 2.1 | `integrador_refaccionaria_reyes/i2_abc_xyz_reposicion.py` | `python integrador_refaccionaria_reyes/i2_abc_xyz_reposicion.py` | Matriz ABC x XYZ, merma económica y tabla de reposición. |
| 2.2 | `integrador_refaccionaria_reyes/i3_asistente_busqueda_local.py` | `python integrador_refaccionaria_reyes/i3_asistente_busqueda_local.py` | Las 6 consultas del asistente (incluye la agotada y la no compatible). |
| 2.2 | `integrador_refaccionaria_reyes/i4_ruta_reparto.py` | `python integrador_refaccionaria_reyes/i4_ruta_reparto.py` | Terminal + imagen salidas/ruta_reparto_optimizada.png. |

### Retos con código

| Subtema | Script | Comando | Captura sugerida |
|---|---|---|---|
| 2.1 | `retos/2_1_reto2_viabilidad_saas.py` | `python retos/2_1_reto2_viabilidad_saas.py` | Tabla de sensibilidad (churn 1-10%) y recomendación. |
| 2.2 | `retos/2_2_reto2_plataforma_multilateral.py` | `python retos/2_2_reto2_plataforma_multilateral.py` | Tabla por take rate y los dos óptimos (con y sin restricción). |
| 2.3 | `retos/2_3_reto2_smoke_test.py` | `python retos/2_3_reto2_smoke_test.py` | CTA, moneda de cambio y los tres escenarios con su veredicto. |
| 2.4 | `retos/2_4_reto1_matriz_eric.py` | `python retos/2_4_reto1_matriz_eric.py` | Matriz ERIC, tabla de costos, ahorro y salidas/lienzo_estrategico_logistica_inversa.png. |
| 2.4 | `retos/2_4_reto2_cinco_fuerzas.py` | `python retos/2_4_reto2_cinco_fuerzas.py` | Tabla de fuerzas, IAE y recomendaciones. |
| 2.5 | `retos/2_5_reto2_trazabilidad_mango.py` | `python retos/2_5_reto2_trazabilidad_mango.py` | Lotes L-0001/2/3 y prueba de manipulación. |
| 2.5 | `retos/2_5_reto3_cuadro_ambidiestra.py` | `python retos/2_5_reto3_cuadro_ambidiestra.py` | Cuadro contable vs aprendizaje y alertas por esquema. |

### Casos de estudio

| Subtema | Script | Comando |
|---|---|---|
| 2.1 | `casos/2_1_caso1_nubeconta.py` | `python casos/2_1_caso1_nubeconta.py` |
| 2.1 | `casos/2_1_caso2_telesalud_oaxaca.py` | `python casos/2_1_caso2_telesalud_oaxaca.py` |
| 2.1 | `casos/2_1_caso3_msp_aiops.py` | `python casos/2_1_caso3_msp_aiops.py` |
| 2.2 | `casos/2_2_caso1_larga_cola.py` | `python casos/2_2_caso1_larga_cola.py` |
| 2.2 | `casos/2_2_caso2_plataforma_autoauxilio.py` | `python casos/2_2_caso2_plataforma_autoauxilio.py` |
| 2.2 | `casos/2_2_caso3_open_core.py` | `python casos/2_2_caso3_open_core.py` |
| 2.3 | `casos/2_3_caso1_empatia_scoring.py` | `python casos/2_3_caso1_empatia_scoring.py` |
| 2.3 | `casos/2_3_caso2_pretotipo_agrodron.py` | `python casos/2_3_caso2_pretotipo_agrodron.py` |
| 2.3 | `casos/2_3_caso3_escenarios.py` | `python casos/2_3_caso3_escenarios.py` |
| 2.4 | `casos/2_4_caso1_oceano_azul.py` | `python casos/2_4_caso1_oceano_azul.py` |
| 2.4 | `casos/2_4_caso2_cinco_fuerzas.py` | `python casos/2_4_caso2_cinco_fuerzas.py` |
| 2.4 | `casos/2_4_caso3_dafo_fintech.py` | `python casos/2_4_caso3_dafo_fintech.py` |
| 2.5 | `casos/2_5_caso1_paywall_heraldo.py` | `python casos/2_5_caso1_paywall_heraldo.py` |
| 2.5 | `casos/2_5_caso2_avotrace.py` | `python casos/2_5_caso2_avotrace.py` |
| 2.5 | `casos/2_5_caso3_farmared_ambidiestra.py` | `python casos/2_5_caso3_farmared_ambidiestra.py` |

## Notas

- Datos de Refaccionaria Reyes: simulados (semilla fija). Sustituir con datos reales tras 30-60 días de captura.
- `casos/2_1_caso1_nubeconta.py`: las cifras narradas en el PDF no coinciden con la salida del script; se conserva el código del profesor tal cual.
- `casos/2_5_caso2_avotrace.py`: el hash cambia en cada corrida porque incluye la hora actual (comportamiento esperado).
- El asistente de búsqueda es un prototipo local con TF-IDF; la fase futura (modelo local de embeddings/LLM, sensores y LED) está descrita en el documento, no implementada.
