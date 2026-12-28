import re
from typing import Match
from langdetect import detect, LangDetectException
from fpdf import FPDF
from docx import Document


def detectar_idioma(texto: str) -> str:
    try:
        return detect(texto)
    except LangDetectException:
        return "unknown"

def encontrar_equivalencia(texto, frase):
    """
    Procura uma expressão no texto, permitindo
    pequenas variações entre as palavras.
    """

    # Divide a expressão nas suas palavras.
    palavras = frase.split()

    # Escapa caracteres especiais de regex.
    palavras = [re.escape(palavra) for palavra in palavras]

    # Permite espaços ou uma palavra intermédia.
    separador = r"(?:\s+\w+)?\s+"

    # Constrói a expressão regular.
    padrao = separador.join(palavras)

    # Procura a expressão ignorando maiúsculas/minúsculas.
    return re.search(padrao, texto, re.IGNORECASE)

def destacar_texto(texto: str, gravidade: dict, equivalencias: dict):
    abusivas = []
    frases_encontradas = set()
    texto_destacado = texto

    for palavra in gravidade['grave'] + gravidade['moderado']:
        padrao = re.compile(palavra, re.IGNORECASE)
        for m in padrao.finditer(texto):
            nivel = 'grave' if palavra in gravidade['grave'] else 'moderado'
            inicio = texto.rfind('.', 0, m.start()) + 1
            fim = texto.find('.', m.end())
            if fim == -1: fim = len(texto)
            frase = texto[inicio:fim].strip()

            if frase not in frases_encontradas:
                frases_encontradas.add(frase)
                abusivas.append({'clausula': frase, 'nivel': nivel})

            def destacar(match: Match[str]) -> str:
                return f'<span style="color:red;font-weight:bold;">{match.group(0)}</span>'

            texto_destacado = re.sub(padrao, destacar, texto_destacado)

    # Percorre as expressões principais e as suas equivalências.
    for clausula, frases in equivalencias.items():

        # Identifica a categoria da expressão principal.
        # Estas categorias correspondem às chaves do config.py.
        if clausula in (
                "taxa",
                "dados pessoais",
                "partilha de dados"
        ):
            nivel = "moderado"

        else:
            nivel = "grave"

        # Percorre as expressões equivalentes.
        for frase in frases:

            # Procura a equivalência e guarda a correspondência encontrada.
            correspondencia = encontrar_equivalencia(texto, frase)

            # Continua apenas se existir uma correspondência.
            if correspondencia:
                # Mostra a expressão realmente encontrada.
                expressao_encontrada = correspondencia.group(0)
                # Guarda a expressão com a classificação correta.
                abusivas.append({
                    "clausula": expressao_encontrada,
                    "nivel": nivel
                })

                # Escolhe a cor conforme a gravidade.
                cor = "red" if nivel == "grave" else "orange"

                # Procura a expressão real no texto destacado.
                # re.escape impede que caracteres especiais sejam
                # interpretados como comandos de expressões regulares.
                padrao_destaque = re.compile(
                    re.escape(expressao_encontrada),
                    re.IGNORECASE
                )

                # Mantém o destaque visual existente.
                texto_destacado = padrao_destaque.sub(
                    lambda match:(
                    f'<span style="color:{cor};font-weight:bold;">'
                    f'{match.group(0)}</span>'
                ),
                    texto_destacado
                )

    # Dicionário que guardará uma entrada por frase.
    clausulas_unicas = {}

    # Percorre todas as correspondências encontradas.
    for item in abusivas:

        # Obtém a expressão identificada.
        expressao = item["clausula"]

        # Procura a expressão no texto original.
        inicio = texto.casefold().find(expressao.casefold())

        # Se não encontrar, mantém a expressão original.
        if inicio == -1:
            frase = expressao.strip()

        else:
            # Encontra o início da frase no contrato.
            inicio_frase = texto.rfind(".", 0, inicio) + 1

            # Encontra o fim da frase.
            fim_frase = texto.find(".", inicio)

            # Se não existir outro ponto, utiliza o fim do texto.
            if fim_frase == -1:
                fim_frase = len(texto)

            # Extrai a frase completa.
            frase = texto[inicio_frase:fim_frase].strip()

        # Cria uma chave para identificar a frase.
        chave = frase.casefold()

        # Se a frase ainda não existe, guarda-a.
        if chave not in clausulas_unicas:

            clausulas_unicas[chave] = {
                "clausula": frase,
                "nivel": item["nivel"]
            }

        # Se já existe e encontramos um padrão grave,
        # atualizamos a classificação para grave.
        elif item["nivel"] == "grave":

            clausulas_unicas[chave]["nivel"] = "grave"

    # Converte o dicionário novamente numa lista.
    abusivas = list(clausulas_unicas.values())

    # Devolve o texto destacado e as cláusulas sem duplicações.
    return texto_destacado, abusivas

def gerar_pdf(texto_destacado, abusivas, resumo):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    texto_limpo = re.sub(r'<.*?>', '', texto_destacado).replace('€', 'EUR')
    pdf.multi_cell(0, 10, "Texto analisado:\n" + texto_limpo)
    pdf.ln(5)

    pdf.cell(0, 10, "Clausulas encontradas:", ln=True)
    for clausula in abusivas:
        nivel = "Grave" if clausula['nivel'] == 'grave' else "Moderado"
        clausula_limpa = clausula['clausula'].replace('€', 'EUR')
        pdf.multi_cell(0, 10, f"- {clausula_limpa} ({nivel})")

    pdf.ln(5)
    pdf.cell(0, 10, "Resumo:", ln=True)
    pdf.multi_cell(0, 10, resumo.replace('€', 'EUR'))

    return pdf.output(dest='S').encode('latin1')

def gerar_docx(texto_destacado, abusivas, resumo):
    doc = Document()
    doc.add_heading("Relatório de Análise de Cláusulas Abusivas", level=1)

    doc.add_heading("Texto analisado:", level=2)
    doc.add_paragraph(re.sub(r'<.*?>', '', texto_destacado))

    doc.add_heading("Cláusulas encontradas:", level=2)
    for clausula in abusivas:
        nivel = "Grave" if clausula['nivel'] == 'grave' else "Moderado"
        doc.add_paragraph(f"- {clausula['clausula']} ({nivel})")

    doc.add_heading("Resumo:", level=2)
    doc.add_paragraph(resumo)

    from io import BytesIO
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.read()
