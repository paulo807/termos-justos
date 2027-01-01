from flask import Flask, render_template, request, Response
from werkzeug.utils import secure_filename
from pypdf import PdfReader
from config import *
from utils import *
from database import *
from analysis_ml import analisar_ml, analisar_combinado


app = Flask(__name__, template_folder="templates", static_folder="static")

criar_tabela()

criar_tabela_termos_abusivos()

ultimo_texto_destacado = ""
ultimo_abusivas = []
ultimo_resumo = ""
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analisar', methods=['POST'])
def analisar():
    texto = ''

    # 1. Se o utilizador colou texto
    if 'termos' in request.form and request.form['termos'].strip():
        texto = request.form['termos']

    # 2. Se o utilizador enviou ficheiro
    elif 'ficheiro' in request.files:
        ficheiro = request.files['ficheiro']
        if ficheiro and ficheiro.filename:
            filename = secure_filename(ficheiro.filename)
            # Se for TXT
            if filename.lower().endswith(".txt"):
                texto = ficheiro.read().decode("utf-8")
            # Se for PDF (vamos implementar depois)
            elif filename.lower().endswith(".pdf"):
                reader = PdfReader(ficheiro.stream)
                texto = ""
                for page in reader.pages:
                    texto += page.extract_text() + '\n'

            elif filename.lower().endswith(".docx"):
                doc = Document(ficheiro.stream)
                texto = ""
                for para in doc.paragraphs:
                    texto += para.text + "\n"

        # ⚡ Fallback: se não houver texto nem ficheiro
        if not texto.strip():
            idioma = "unknown"
            abusivas = []
            resumo = ""
            return render_template("resultado.html",
                                   idioma=idioma,
                                   texto_destacado="",
                                   abusivas=abusivas,
                                   resumo=resumo,
                                   graves=0,
                                   moderadas=0)

    idioma = detectar_idioma(texto)
    gravidade = {"pt": gravidade_pt, "en": gravidade_en, "es": gravidade_es}.get(idioma, gravidade_pt)
    equivalencias = {"pt": equivalencias_pt, "en": equivalencias_en, "es": equivalencias_es}.get(idioma, {})

    texto_destacado, abusivas = destacar_texto(texto, gravidade, equivalencias)

    graves = sum(1 for a in abusivas if a['nivel'] == 'grave')
    moderadas = sum(1 for a in abusivas if a['nivel'] == 'moderado')
    resumo = f'Foram encontrados {len(abusivas)} cláusulas abusivas: {graves} graves e {moderadas} moderadas.'

    global ultimo_texto_destacado, ultimo_abusivas, ultimo_resumo
    ultimo_texto_destacado, ultimo_abusivas, ultimo_resumo = texto_destacado, abusivas, resumo



    # -------------------
    # MACHINE LEARNING
    # -------------------

    # Envia o contrato para o motor de IA
    resultado_ml = analisar_ml(texto)

    # Executa a análise combinada sobre o contrato.
    # Cada cláusula será avaliada pelas regras e pelo ML.
    resultado_combinado = analisar_combinado(
        texto,
        gravidade,
        equivalencias
    )

    # Conta as cláusulas graves identificadas pela análise combinada.
    graves_combinadas = sum(
        1 for item in resultado_combinado
        if item["classificacao_final"].startswith("grave")
    )

    # Conta as cláusulas moderadas identificadas pela análise combinada.
    moderadas_combinadas = sum(
        1 for item in resultado_combinado
        if item["classificacao_final"].startswith("moderada")
    )

    # Calcula o total de cláusulas suspeitas.
    total_combinadas = graves_combinadas + moderadas_combinadas

    # Mostra os resultados no terminal para verificar.
    print("Graves combinadas:", graves_combinadas)
    print("Moderadas combinadas:", moderadas_combinadas)
    print("Total combinado:", total_combinadas)

    # Cria o resumo utilizando os resultados combinados.
    resumo_combinado = (
        f"Foram identificadas {total_combinadas} cláusulas suspeitas: "
        f"{graves_combinadas} graves e "
        f"{moderadas_combinadas} moderadas."
    )

    # Lista que guardará as cláusulas suspeitas
    # num formato compatível com a base de dados.
    abusivas_combinadas = []

    # Percorre os resultados da análise combinada.
    for item in resultado_combinado:

        # Obtém a avaliação final.
        classificacao = item["classificacao_final"]

        # Verifica se a cláusula foi classificada como grave.
        if classificacao.startswith("grave"):
            nivel = "grave"

        # Verifica se foi classificada como moderada.
        elif classificacao.startswith("moderada"):
            nivel = "moderado"

        # Ignora classificações normais ou inconclusivas
        # nesta lista de cláusulas suspeitas.
        else:
            continue

        # Guarda a cláusula no formato utilizado pelo sistema.
        abusivas_combinadas.append({
            "clausula": item["texto"],
            "nivel": nivel
        })

        # Mostra as cláusulas que serão utilizadas no histórico.
        print("Cláusulas combinadas para guardar:")

        for item in abusivas_combinadas:
            print(item)

    # Guarda no histórico os resultados da análise combinada.
    salvar_analise(
        texto,
        idioma,
        abusivas_combinadas,
        resumo_combinado
    )

    # Atualiza os dados utilizados pelas exportações.
    # A lista de cláusulas e o resumo passam a representar
    # a análise combinada.

    ultimo_abusivas = abusivas_combinadas

    ultimo_resumo = resumo_combinado

    # Mostra os resultados no terminal do PyCharm.
    print('analise combinada: ')
    for item in resultado_combinado:
        print(item)
    
    return render_template("resultado.html",
                           idioma=idioma,
                           texto_destacado=texto_destacado,
                           abusivas=abusivas,
                           resumo=resumo,
                           graves=graves,
                           resultado_ml=resultado_ml,
                           resultado_combinado=resultado_combinado,
                           moderadas=moderadas,
                           graves_combinadas=graves_combinadas,
                           moderadas_combinadas=moderadas_combinadas,
                           resumo_combinado=resumo_combinado,
                           )

@app.route('/historico')
def historico():
    analises = listar_analises()
    return render_template('historico.html', analises=analises)

@app.route('/analise/<int:id>')
def ver_analise(id):
    analise = obter_analise(id)
    if analise:
        return render_template('analise.html', analise=analise)
    else:
        return 'analise nao encontrada', 404

@app.route('/download_pdf')
def download_pdf():
    response = Response(gerar_pdf(ultimo_texto_destacado, ultimo_abusivas, ultimo_resumo))
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'attachment; filename=relatorio.pdf'
    return response

@app.route('/download_docx')
def download_docx():
    response = Response(gerar_docx(ultimo_texto_destacado, ultimo_abusivas, ultimo_resumo))
    response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    response.headers['Content-Disposition'] = 'attachment; filename=relatorio.docx'
    return response



if __name__ == '__main__':
    app.run(debug=True)
