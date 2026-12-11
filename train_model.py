import pandas as pd

# Transforma texto em números
from sklearn.feature_extraction.text import CountVectorizer

# Lê o ficheiro CSV
df = pd.read_csv('dataset.csv')

# Mostra as primeiras 5 linhas
print(df.head())

# Criar o vetorizador
vectorizer = CountVectorizer()

# Transformar todos os textos em números
X = vectorizer.fit_transform(df["texto"])

# Mostrar dimensão da matriz criada
print(X.shape)

# Mostra quantidade de linhas e colunas
print(df.shape)

# Mostra os nomes das colunas
print(df.columns)

# Mostra as classes existentes
print(df['classe'].value_counts())

# Mostrar distribuição percentual
print(df['classe'].value_counts(normalize=True) * 100)

print(type(X))

# Divide os dados em treino e teste
from sklearn.model_selection import train_test_split

# Algoritmo de Machine Learning
from sklearn.naive_bayes import MultinomialNB

# Métricas de avaliação
from sklearn.metrics import classification_report

# X = textos transformados em números
# y = classes reais (grave, moderada, normal)

y = df['classe']

# Divide:
# 80% para aprender
# 20% para testar
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size= 0.2, random_state= 42)

# Cria o classificador

modelo = MultinomialNB()

# Ensina o modelo

modelo.fit(X_train, y_train)

# Faz previsões
previsoes = modelo.predict(X_test)

print(classification_report(y_test, previsoes))


import joblib

# Guarda o modelo treinado
joblib.dump(modelo, 'modelo.pkl')

# Guarda também o vectorizer
joblib.dump(vectorizer, 'vectorizer.pkl')

print('modelo guardado com sucesso')
