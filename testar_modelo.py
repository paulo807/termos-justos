# Biblioteca para abrir ficheiros.pkl
import joblib

# Carrega o modelo treinado
modelo = joblib.load('modelo.pkl')

# Carrega o vectorizer
vectorizer = joblib.load('vectorizer.pkl')

# Texto para teste
texto = ["A empresa pode cancelar unilateralmente o contrato",

    "O fornecedor pode transferir a posição contratual sem consentimento prévio do cliente",
    
    "Multa de 30% do valor residual do contrato em caso de cancelamento antecipado",
    
    "O cliente renuncia ao direito de contestação",

    "A empresa pode partilhar dados pessoais",

    "O trabalhador receberá salário mensal",

    "O contrato permite atualização periódica dos preços, com aviso prévio de 15 dias",

    "O pagamento deverá ser efetuado até ao dia 10"]
for textos in texto:

    # Transforma texto em números
    texto_vetorizado = vectorizer.transform([textos])

    # Faz previsão
    resultado = modelo.predict(texto_vetorizado)

    print()
    # Mostra resultado
    print('frase: ', textos)
    print('classificacao: ', resultado[0])