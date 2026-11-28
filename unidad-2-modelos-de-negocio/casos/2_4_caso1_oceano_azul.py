"""
Subtema 2.4 - Caso 1: Estrategia del Oceano Azul (Matriz ERIC) en educacion/empleo: emparejamiento con IA.
Codigo del material del profesor (modelos_de_gestion_informatica_2_24.pdf), con el formato reparado
(el PDF parte renglones y desplaza la sangria). La logica no se modifico.
"""
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

def emparejar_candidatos_con_vacantes(df_candidatos: pd.DataFrame, df_vacantes: pd.DataFrame) -> pd.DataFrame:
    # 1. Normalización de matrices de habilidades (Escala 0 a 1)
    # Habilidades evaluadas: [Python, React, SQL, Cloud_AWS, Docker, English_Proficiency]
    matriz_candidatos = df_candidatos.values
    matriz_vacantes = df_vacantes.values

    # 2. Cálculo de similitud de cosenos entre candidatos y vacantes
    similitud = cosine_similarity(matriz_candidatos, matriz_vacantes)

    resultados = []
    for i, candidato in enumerate(df_candidatos.index):
        mejor_match_idx = np.argmax(similitud[i])
        score_compatibilidad = similitud[i][mejor_match_idx]

        vacante_nombre = df_vacantes.index[mejor_match_idx]

        resultados.append({
            "Candidato": candidato,
            "Mejor_Vacante": vacante_nombre,
            "Compatibilidad_Pct": round(score_compatibilidad * 100, 1),
            "Estatus_Contratacion": "LISTO PARA ENTREVISTA (>85%)" if score_compatibilidad >= 0.85 else "CAPACITACIÓN ADICIONAL"
        })

    return pd.DataFrame(resultados)

if __name__ == "__main__":
    print("=== MOTOR DE EMPAREJAMIENTO LABORAL IA: CÓDIGO UPIICSA ===")

    habilidades = ["Python", "React", "SQL", "Cloud_AWS", "Docker", "English"]

    # Perfiles de graduados del Bootcamp (Escala de dominio de 0.0 a 1.0)
    candidatos = {
        "Carlos_Mendoza": [0.90, 0.40, 0.85, 0.80, 0.75, 0.70], # Backend / Cloud
        "Sofia_Lara": [0.40, 0.95, 0.60, 0.50, 0.40, 0.90], # Frontend / UI
        "Jorge_Ramirez": [0.85, 0.80, 0.90, 0.85, 0.80, 0.85] # Full-Stack Senior
    }
    df_cand = pd.DataFrame.from_dict(candidatos, orient='index', columns=habilidades)

    # Perfiles de vacantes abiertas en empresas aliadas (México y EE.UU.)
    vacantes = {
        "SaaS_Fintech_CDMX_Backend": [0.90, 0.30, 0.80, 0.80, 0.70, 0.60],
        "ECommerce_US_Remote_Frontend": [0.30, 0.90, 0.50, 0.40, 0.30, 0.85],
        "Cloud_Consulting_MTY_DevOps": [0.80, 0.50, 0.70, 0.95, 0.90, 0.80]
    }
    df_vac = pd.DataFrame.from_dict(vacantes, orient='index', columns=habilidades)

    df_matching = emparejar_candidatos_con_vacantes(df_cand, df_vac)
    print(df_matching.to_string(index=False))
