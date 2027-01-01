import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

# Transforma texto em números
from sklearn.feature_extraction.text import CountVectorizer

# Lê o ficheiro CSV
df = pd.read_csv('dataset.csv')

# Lê os novos exemplos sem modificar o dataset original.
novos = pd.read_csv("novos_exemplos.csv")

# Mostra os novos exemplos.
print("\nNovos exemplos:")
print(novos.to_string(index=False))

# Verifica se as colunas estão corretas.
print("\nColunas:", novos.columns.tolist())

# Verifica se existem valores em falta.
print("\nValores em falta:")
print(novos.isnull().sum())

# Procura textos já existentes no dataset original.
repetidos = novos[
    novos["texto"].isin(df["texto"])
]

print("\nTextos já existentes:", len(repetidos))

# Junta temporariamente os dois conjuntos de dados.
# ignore_index=True cria uma nova numeração das linhas.
dataset_expandido = pd.concat(
    [df, novos],
    ignore_index=True
)

# Mostra a quantidade total de exemplos.
print("Total de exemplos:", len(dataset_expandido))

# Conta os exemplos de cada categoria.
print("\nDistribuição das classes:")
print(dataset_expandido["classe"].value_counts())

# Mostra a distribuição percentual.
print("\nDistribuição percentual:")
print(
    dataset_expandido["classe"].value_counts(
        normalize=True
    ) * 100
)

# Mostra as primeiras 5 linhas
print(df.head())

# Criar o vetorizador
vectorizer = CountVectorizer()

# Transformar todos os textos em números

# Mostrar dimensão da matriz criada


# Mostra quantidade de linhas e colunas
print(df.shape)

# Mostra os nomes das colunas
print(df.columns)

# Mostra as classes existentes
print(df['classe'].value_counts())

# Mostrar distribuição percentual
print(df['classe'].value_counts(normalize=True) * 100)



# Divide os dados em treino e teste
from sklearn.model_selection import train_test_split

# Algoritmo de Machine Learning
from sklearn.naive_bayes import MultinomialNB

# Métricas de avaliação
from sklearn.metrics import classification_report

# Separa os textos das classificações.
textos = df["texto"]
classes = df["classe"]

# Divide os textos antes de treinar o vectorizador.
X_train_texto, X_test_texto, y_train, y_test = train_test_split(
    textos,
    classes,
    test_size=0.2,
    random_state=42,
    stratify=classes
)

# Acrescenta os novos textos apenas ao conjunto de treino.
X_train_expandido = pd.concat(
    [X_train_texto, novos["texto"]],
    ignore_index=True
)

# Acrescenta as classificações correspondentes.
y_train_expandido = pd.concat(
    [y_train, novos["classe"]],
    ignore_index=True
)

# Verifica a quantidade de exemplos.
print("Treino original:", len(X_train_texto))
print("Treino expandido:", len(X_train_expandido))
print("Teste preservado:", len(X_test_texto))

# Aprende o vocabulário apenas com os textos de treino.
X_train = vectorizer.fit_transform(X_train_texto)

# Transforma os textos de teste utilizando
# o vocabulário aprendido no treino.
X_test = vectorizer.transform(X_test_texto)

# Mostra as dimensões das matrizes.
print("Treino:", X_train.shape)
print("Teste:", X_test.shape)

# Cria o classificador

modelo = MultinomialNB()

# Ensina o modelo

modelo.fit(X_train, y_train)

# Faz previsões
previsoes = modelo.predict(X_test)

print(classification_report(y_test, previsoes))

# ----------------------------------------
# TREINO EXPERIMENTAL COM NOVOS EXEMPLOS
# ----------------------------------------

# Cria um vectorizador independente.
vectorizer_novo = CountVectorizer()

# Aprende o vocabulário com os 246 exemplos.
X_train_novo = vectorizer_novo.fit_transform(
    X_train_expandido
)

# Transforma os mesmos 60 exemplos de teste.
# Não aprende palavras novas nesta operação.
X_test_novo = vectorizer_novo.transform(
    X_test_texto
)

# Cria um novo classificador.
modelo_novo = MultinomialNB()

# Treina o novo modelo.
modelo_novo.fit(
    X_train_novo,
    y_train_expandido
)

# Faz previsões sobre os exemplos de teste.
previsoes_novas = modelo_novo.predict(
    X_test_novo
)

# Apresenta os resultados.
print("\nRESULTADOS DO MODELO EXPANDIDO:")

print(
    classification_report(
        y_test,
        previsoes_novas
    )
)

# ----------------------------------------
# IDENTIFICAR PREVISÕES INCORRETAS
# ----------------------------------------

# Cria uma tabela com os textos de teste,
# as classificações reais e as previsões.
comparacao = pd.DataFrame({
    "texto": X_test_texto.to_numpy(),
    "classe_real": y_test.to_numpy(),
    "previsao": previsoes_novas
})

# Seleciona apenas os exemplos em que
# a previsão foi diferente da classe real.
erros = comparacao[
    comparacao["classe_real"] != comparacao["previsao"]
]

# Mostra os erros encontrados.
print("\nERROS DO MODELO EXPANDIDO:")

print(
    erros.to_string(index=False)
)

# ----------------------------------------
# COMPARAR OS ERROS DOS DOIS MODELOS
# ----------------------------------------

# Cria uma tabela com as previsões dos dois modelos.
comparacao_modelos = pd.DataFrame({
    "texto": X_test_texto.to_numpy(),
    "classe_real": y_test.to_numpy(),
    "original": previsoes,
    "expandido": previsoes_novas
})

# Seleciona as frases em que os modelos discordaram.
diferencas = comparacao_modelos[
    comparacao_modelos["original"] !=
    comparacao_modelos["expandido"]
]

# Mostra as diferenças.
print("\nDIFERENÇAS ENTRE OS MODELOS:")

if diferencas.empty:
    print("Os dois modelos produziram as mesmas classificações.")
else:
    print(diferencas.to_string(index=False))

# Frases utilizadas anteriormente no diagnóstico.
frases_teste = [
    "O contrato tem caráter irrevogável",
    "O trabalhador receberá salário mensal",
    "A empresa poderá partilhar dados pessoais com terceiros"
]

print("\nCOMPARAÇÃO DAS PREVISÕES:")

for frase in frases_teste:

    # Transforma a frase com o vectorizador original.
    vetor_original = vectorizer.transform([frase])

    # Transforma a frase com o novo vectorizador.
    vetor_novo = vectorizer_novo.transform([frase])

    # Obtém a previsão dos dois modelos.
    previsao_original = modelo.predict(vetor_original)[0]
    previsao_nova = modelo_novo.predict(vetor_novo)[0]

    # Apresenta os resultados.
    print("\nFrase:", frase)
    print("Modelo original:", previsao_original)
    print("Modelo expandido:", previsao_nova)

    # Compara as características reconhecidas.
    print("Características originais:", vetor_original.nnz)
    print("Características novas:", vetor_novo.nnz)

# ----------------------------------------
# MODELO EXPERIMENTAL COM BIGRAMAS
# ----------------------------------------

# Cria um vectorizador que reconhece
# palavras individuais e pares de palavras.
vectorizer_bigramas = CountVectorizer(
    ngram_range=(1, 2)
)

# Aprende o vocabulário com os textos de treino.
X_train_bigramas = vectorizer_bigramas.fit_transform(
    X_train_expandido
)

# Transforma os mesmos textos de teste.
X_test_bigramas = vectorizer_bigramas.transform(
    X_test_texto
)

# Cria um terceiro modelo independente.
modelo_bigramas = MultinomialNB()

# Treina o modelo com as novas características.
modelo_bigramas.fit(
    X_train_bigramas,
    y_train_expandido
)

# Faz previsões sobre os 60 exemplos de teste.
previsoes_bigramas = modelo_bigramas.predict(
    X_test_bigramas
)

# Mostra os resultados.
print("\nRESULTADOS DO MODELO COM BIGRAMAS:")

print(
    classification_report(
        y_test,
        previsoes_bigramas
    )
)

# ----------------------------------------
# COMPARAR MODELO EXPANDIDO E BIGRAMAS
# ----------------------------------------

# Cria uma tabela com as previsões dos dois modelos.
comparacao_bigramas = pd.DataFrame({
    "texto": X_test_texto.to_numpy(),
    "classe_real": y_test.to_numpy(),
    "expandido": previsoes_novas,
    "bigramas": previsoes_bigramas
})

# Seleciona apenas as previsões diferentes.
diferencas_bigramas = comparacao_bigramas[
    comparacao_bigramas["expandido"] !=
    comparacao_bigramas["bigramas"]
]

# Apresenta os resultados.
print("\nPREVISÕES ALTERADAS PELOS BIGRAMAS:")

if diferencas_bigramas.empty:
    print("Nenhuma previsão foi alterada.")
else:
    print(diferencas_bigramas.to_string(index=False))

# ----------------------------------------
# MODELO EXPERIMENTAL COM TF-IDF
# ----------------------------------------

# Cria um vectorizador TF-IDF.
# Utiliza palavras individuais e pares de palavras.
vectorizer_tfidf = TfidfVectorizer(
    ngram_range=(1, 2)
)

# Aprende o vocabulário apenas com os textos de treino.
X_train_tfidf = vectorizer_tfidf.fit_transform(
    X_train_expandido
)

# Transforma os textos de teste sem aprender palavras novas.
X_test_tfidf = vectorizer_tfidf.transform(
    X_test_texto
)

# Cria um classificador independente.
modelo_tfidf = MultinomialNB()

# Treina o modelo.
modelo_tfidf.fit(
    X_train_tfidf,
    y_train_expandido
)

# Faz previsões.
previsoes_tfidf = modelo_tfidf.predict(
    X_test_tfidf
)

# Apresenta o relatório.
print("\nRESULTADOS DO MODELO TF-IDF:")

print(
    classification_report(
        y_test,
        previsoes_tfidf
    )
)

# ----------------------------------------
# COMPARAR BIGRAMAS COM TF-IDF
# ----------------------------------------

# Cria uma tabela com os resultados dos dois modelos.
comparacao_tfidf = pd.DataFrame({
    "texto": X_test_texto.to_numpy(),
    "classe_real": y_test.to_numpy(),
    "bigramas": previsoes_bigramas,
    "tfidf": previsoes_tfidf
})

# Seleciona apenas os exemplos com previsões diferentes.
diferencas_tfidf = comparacao_tfidf[
    comparacao_tfidf["bigramas"] !=
    comparacao_tfidf["tfidf"]
]

# Mostra as diferenças.
print("\nDIFERENÇAS ENTRE BIGRAMAS E TF-IDF:")

if diferencas_tfidf.empty:
    print("Nenhuma previsão foi alterada.")
else:
    print(diferencas_tfidf.to_string(index=False))

'''
import joblib

# Guarda o modelo treinado
joblib.dump(modelo, 'modelo.pkl')

# Guarda também o vectorizer
joblib.dump(vectorizer, 'vectorizer.pkl')

print('modelo guardado com sucesso')
'''