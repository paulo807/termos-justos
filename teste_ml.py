from ml import classificar_contrato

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