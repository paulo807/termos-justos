'''from ml import classificar_contrato

frases = [

    'O Contratante concede permissão total para a recolha e processamento dos seus dados pessoais. Fica expressamente estipulada a partilha de dados com parceiros comerciais e terceiros para efeitos de publicidade e análise de mercado. O consentimento prestado nesta cláusula tem caráter irrevogável, renunciando o Contratante a qualquer pedido de eliminação da informação.'


]

for frase in frases:

    print()
    print("Frase:", frase)

    print(
        "Resultado:",
        classificar_contrato(frase)
    )
'''
# Importa a função do módulo
from analysis_ml import analisar_combinado
from config import gravidade_pt, equivalencias_pt


texto = """
O contrato tem caráter irrevogável.
O trabalhador receberá salário mensal.
A empresa poderá partilhar dados pessoais com terceiros.

"""

resultado = analisar_combinado(texto, gravidade_pt, equivalencias_pt)

for item in resultado:
    print("\nCláusula:", item["texto"])

    print("Regras tradicionais:", item["nivel_regras"])

    print("Machine Learning:", item["nivel_ml"])

    print("Concordam?", item["concordam"])

    print("Estado:", item["estado"])

    # Mostra a avaliação final provisória.
    print(
        "Classificação final:",
        item["classificacao_final"]
    )
'''
from analysis_ml import definir_classificacao_final

# Simula uma divergência entre os sistemas.
comparacao = {
    "nivel_regras": "grave",
    "nivel_ml": "grave",
    "concordam": False,
    "estado": "concordância"
}

# Obtém a avaliação provisória.
resultado = definir_classificacao_final(comparacao)

print("Classificação final:", resultado)
'''