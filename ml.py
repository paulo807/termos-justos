# Biblioteca usada para abrir modelos guardados
import joblib



# Carrega o modelo treinado
modelo = joblib.load('modelo.pkl')

# Carrega o vectorizer treinado
vectorizer = joblib.load('vectorizer.pkl')

#Recebe texto e devolve: grave moderada normal
def classificar_texto(texto):

    # Transforma texto em números
    texto_vetorizado = vectorizer.transform([texto])

    # Faz previsão
    resultado = modelo.predict(texto_vetorizado)

    # Devolve apenas grave/moderada/normal
    # Converte o resultado do numpy para texto normal
    return str(resultado[0])

def classificar_contrato(texto):

    resultados = []

    clausulas = texto.split('.')

    for clausula in clausulas:

        clausula = clausula.strip()

        if not clausula:
            continue

        nivel = classificar_texto(clausula)

        resultados.append({'texto': clausula, 'nivel': nivel})

    return resultados