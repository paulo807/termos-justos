# importa a funcao criada no ml.py
from ml import classificar_contrato

def analisar_ml(texto):
    """
       Analisa um contrato usando Machine Learning.
       """
    return classificar_contrato(texto)

def comparar_classificacoes(nivel_regras, nivel_ml):
    """
        Compara a classificação das regras tradicionais
        com a classificação do Machine Learning.

        Devolve também o estado da comparação.
        """
    # Se as regras não encontraram nenhum padrão,
    # não podemos afirmar que existe uma divergência.
    if nivel_regras == 'sem correspondência':
        estado = 'sem correspondência'
        concordam = None


    # Se as classificações forem iguais, existe concordância.
    elif nivel_regras == nivel_ml:
        estado = 'concordancia'
        concordam = True

    # Se forem diferentes, existe divergência.
    else:
        estado = 'divergência'
        concordam = False

    # Devolve os resultados organizados num dicionário.
    return {"nivel_regras": nivel_regras,
        "nivel_ml": nivel_ml,
        "concordam": concordam,
        "estado": estado }

def definir_classificacao_final(comparacao):
    """
    Prepara uma avaliação provisória a partir
    da comparação entre regras e Machine Learning.
    """

    # Recupera os resultados da comparação.
    nivel_regras = comparacao["nivel_regras"]
    nivel_ml = comparacao["nivel_ml"]
    estado = comparacao["estado"]

    # Quando os sistemas concordam,
    # podemos apresentar a classificação partilhada.
    if estado == "concordância":
        classificacao = nivel_ml

    # Quando as regras não encontram correspondência,
    # apresentamos a previsão do ML separadamente.
    elif estado == "sem correspondência":
        classificacao = "previsão: " + nivel_ml

    # Quando existe divergência,
    # não escolhemos automaticamente uma classificação.
    else:
        classificacao = "revisão necessária"

    # Devolve o resultado provisório.
    return classificacao

def analisar_combinado(texto, gravidade, equivalencias):
    """
        Compara as regras tradicionais com o Machine Learning,
        analisando cada cláusula individualmente.
        """
    # Importamos a função que já existe no utils.py.
    from utils import destacar_texto

    # O ML divide o contrato e classifica cada cláusula.
    resultados_ml = analisar_ml(texto)

    # Lista onde guardaremos as comparações.
    resultados = []

    # Percorre as cláusulas classificadas pelo ML.
    for item in resultados_ml:

        # Obtém o texto da cláusula atual.
        clausula = item['texto']

        # Obtém a classificação do Machine Learning.
        nivel_ml = item['nivel']

        # Aplica as regras tradicionais à mesma cláusula.
        _, abusivas = destacar_texto(
            clausula,
            gravidade,
            equivalencias
        )

        # Se as regras encontraram correspondências,
        # recolhemos os níveis identificados
        niveis = [a['nivel'] for a in abusivas]

        if 'grave' in niveis:
            nivel_regras = 'grave'

        elif 'moderado' in niveis:
            nivel_regras = 'moderada'

        else:
            # Nenhuma regra encontrou correspondência.
            nivel_regras = 'sem correspondência'

        # Compara a classificação tradicional com a do ML.
        comparacao = comparar_classificacoes(
            nivel_regras,
            nivel_ml
        )

        # Utiliza a função que criámos na etapa anterior
        # para obter uma classificação final provisória.
        classificacao_final = definir_classificacao_final(
            comparacao
        )

        # Guarda todas as informações da cláusula.
        resultados.append({
            "texto": clausula,

            # Mantém as classificações e o estado da comparação.
            **comparacao,

            # Acrescenta a avaliação final provisória.
            "classificacao_final": classificacao_final
        })

    return resultados