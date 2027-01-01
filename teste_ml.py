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
'''
resultado = analisar_combinado(texto, gravidade_pt, equivalencias_pt)

for item in resultado:
    print("\nCláusula:", item["texto"])

    #print("Regras tradicionais:", item["nivel_regras"])

    #print("Machine Learning:", item["nivel_ml"])

    #print("Concordam?", item["concordam"])

    #print("Estado:", item["estado"])

    # Mostra a avaliação final provisória.
    print(
        "Classificação final:",
        item["classificacao_final"]
    )'''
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
'''
from utils import destacar_texto
from config import gravidade_pt, equivalencias_pt

# Texto que anteriormente gerava uma duplicação.
texto = """
O contrato tem caráter irrevogável.
O trabalhador receberá salário mensal.
A empresa poderá partilhar dados pessoais com terceiros.
"""

# Executa a análise tradicional.
texto_destacado, abusivas = destacar_texto(
    texto,
    gravidade_pt,
    equivalencias_pt
)

# Mostra os resultados.
for item in abusivas:
    print(item)

# Conta as cláusulas identificadas.
print("Total:", len(abusivas))'''
'''

from utils import encontrar_equivalencia

frase = "decisão definitiva"

texto_1 = "A decisão definitiva será comunicada."
texto_2 = "A decisão será definitiva."
texto_3 = "A data definitiva será comunicada."

print("Teste 1:", bool(encontrar_equivalencia(texto_1, frase)))
print("Teste 2:", bool(encontrar_equivalencia(texto_2, frase)))
print("Teste 3:", bool(encontrar_equivalencia(texto_3, frase)))
'''


# Importa o vectorizador e a função de classificação.
from ml import vectorizer, classificar_texto


# Frases utilizadas para investigar o comportamento do modelo.
frases = [
    "O contrato tem caráter irrevogável",
    "O trabalhador receberá salário mensal",
    "A empresa poderá partilhar dados pessoais com terceiros"
]


# Percorre cada frase.
for frase in frases:

    # Transforma a frase em números.
    vetor = vectorizer.transform([frase])

    # Conta quantas características do vocabulário
    # foram ativadas pela frase.
    caracteristicas = vetor.nnz

    # Obtém a classificação produzida pelo modelo.
    classificacao = classificar_texto(frase)

    # Apresenta o diagnóstico.
    print("\nFrase:", frase)
    print("Características reconhecidas:", caracteristicas)
    print("Classificação:", classificacao)


# Obtém os nomes das características aprendidas.
nomes_caracteristicas = vectorizer.get_feature_names_out()

# Frases que queremos investigar.
frases = [
    "O contrato tem caráter irrevogável",
    "O trabalhador receberá salário mensal",
    "A empresa poderá partilhar dados pessoais com terceiros"
]

# Percorre cada frase.
for frase in frases:

    # Transforma a frase numa representação numérica.
    vetor = vectorizer.transform([frase])

    # Obtém as posições das características ativadas.
    indices = vetor.nonzero()[1]

    # Recupera os nomes das características reconhecidas.
    palavras_reconhecidas = nomes_caracteristicas[indices]

    print("\nFrase:", frase)

    print("Características reconhecidas:")

    for palavra in palavras_reconhecidas:
        print("-", palavra)