"""
Subtema 2.2 - Caso 1: Patron Larga Cola con impresion bajo demanda y recomendacion con IA.
Codigo del material del profesor (modelos_de_gestion_informatica_2_24.pdf), con el formato reparado
(el PDF parte renglones y desplaza la sangria). La logica no se modifico.
"""
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

def recomendar_titulos_larga_cola(matriz_usuarios_libros: pd.DataFrame, id_usuario_objetivo: str, top_n: int = 3) -> list:
    # 1. Cálculo de similitud de cosenos entre todos los usuarios
    matriz_similitud = cosine_similarity(matriz_usuarios_libros)
    df_similitud = pd.DataFrame(matriz_similitud, index=matriz_usuarios_libros.index, columns=matriz_usuarios_libros.index)

    # 2. Identificar usuarios más similares al usuario objetivo (excluyéndose a sí mismo)
    usuarios_similares = df_similitud[id_usuario_objetivo].drop(id_usuario_objetivo).sort_values(ascending=False)

    # 3. Ponderar las calificaciones de libros de nicho no leídos por el usuario
    libros_leidos = matriz_usuarios_libros.loc[id_usuario_objetivo]
    libros_no_leidos = libros_leidos[libros_leidos == 0].index

    puntuaciones_recomendacion = {}
    for libro in libros_no_leidos:
        calificaciones_pares = matriz_usuarios_libros.loc[usuarios_similares.index, libro]
        pesos_similitud = usuarios_similares

        # Filtro: solo considerar pares que hayan calificado el libro
        pares_validos = calificaciones_pares > 0
        if pares_validos.sum() > 0:
            score_estimado = np.dot(calificaciones_pares[pares_validos], pesos_similitud[pares_validos]) / pesos_similitud[pares_validos].sum()
            puntuaciones_recomendacion[libro] = round(score_estimado, 3)

    # 4. Ordenar y retornar los mejores títulos de la cola larga
    ranking = sorted(puntuaciones_recomendacion.items(), key=lambda x: x[1], reverse=True)
    return ranking[:top_n]

if __name__ == "__main__":
    print("=== MOTOR DE RECOMENDACIÓN LARGA COLA: IPN-CONNECT ===")

    # Simulación de matriz de calificaciones (1 a 5) de estudiantes y títulos especializados
    # Libros: 2 Best-Sellers (Calculo_James, Fisica_Sears) y 4 de Larga Cola (Compiladores_Aho, Cripto_Kaufman, Sistemas_Silber, Logica_Smullyan)
    datos = {
        "Calculo_James": [5, 4, 5, 0, 0, 5],
        "Fisica_Sears": [4, 5, 4, 0, 0, 4],
        "Compiladores_Aho": [5, 4, 0, 5, 4, 0],
        "Cripto_Kaufman": [4, 0, 0, 5, 5, 0],
        "Sistemas_Silber": [0, 5, 0, 4, 5, 0],
        "Logica_Smullyan": [0, 0, 0, 4, 5, 0]
    }
    estudiantes = ["Alumno_UPIICSA_1", "Alumno_UPIICSA_2", "Alumno_Escom", "Tesista_Cripto", "Investigador_IA", "Novato_Primer_Sem"]
    df_matriz = pd.DataFrame(datos, index=estudiantes)

    usuario_test = "Alumno_UPIICSA_1"
    recomendaciones = recomendar_titulos_larga_cola(df_matriz, usuario_test, top_n=2)

    print(f"Historial del usuario [{usuario_test}]:")
    print(df_matriz.loc[usuario_test][df_matriz.loc[usuario_test] > 0])
    print(f"\nRecomendaciones de Nicho (Larga Cola) generadas por IA:")
    for libro, score in recomendaciones:
        print(f" -> Título: {libro} | Relevancia Estimada: {score}/5.0")
