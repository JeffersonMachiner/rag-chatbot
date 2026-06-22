import os
import json
import anthropic
import pdfplumber
from flask import Flask, render_template, request, jsonify, session
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "chave-secreta-rag-chatbot"

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

# ── Funções de RAG simples ────────────────────────────────────────────────────

def extrair_texto_pdf(caminho_pdf: str) -> str:
    """Extrai todo o texto do PDF página por página."""
    texto = ""
    with pdfplumber.open(caminho_pdf) as pdf:
        for pagina in pdf.pages:
            conteudo = pagina.extract_text()
            if conteudo:
                texto += conteudo + "\n\n"
    return texto.strip()


def dividir_em_chunks(texto: str, tamanho: int = 800, sobreposicao: int = 100) -> list[str]:
    """
    Divide o texto em pedaços (chunks) com uma pequena sobreposição
    para não perder contexto nas bordas.
    """
    chunks = []
    inicio = 0
    while inicio < len(texto):
        fim = inicio + tamanho
        chunks.append(texto[inicio:fim])
        inicio += tamanho - sobreposicao
    return chunks


def buscar_chunks_relevantes(pergunta: str, chunks: list[str], top_k: int = 4) -> list[str]:
    """
    Busca simples por palavras-chave: conta quantas palavras da pergunta
    aparecem em cada chunk e retorna os mais relevantes.
    (Não precisa de banco vetorial — funciona bem para provas e demos.)
    """
    palavras = set(pergunta.lower().split())
    pontuados = []
    for chunk in chunks:
        chunk_lower = chunk.lower()
        score = sum(1 for p in palavras if p in chunk_lower)
        pontuados.append((score, chunk))

    pontuados.sort(key=lambda x: x[0], reverse=True)
    return [chunk for _, chunk in pontuados[:top_k]]


def responder(pergunta: str, contexto: str) -> str:
    """Chama a API da Anthropic com o contexto recuperado."""
    system_prompt = (
        "Você é um assistente que responde SOMENTE com base no documento fornecido. "
        "Se a resposta não estiver no documento, diga exatamente: "
        "'Não encontrei essa informação no documento.' "
        "Nunca invente ou adicione informações externas."
    )

    mensagem = (
        f"Documento:\n{contexto}\n\n"
        f"Pergunta: {pergunta}"
    )

    resposta = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=system_prompt,
        messages=[{"role": "user", "content": mensagem}],
    )
    return resposta.content[0].text


# ── Armazenamento em memória (simples, sem banco de dados) ────────────────────
pdf_chunks: list[str] = []
pdf_nome: str = ""


# ── Rotas Flask ───────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html", pdf_carregado=bool(pdf_chunks), pdf_nome=pdf_nome)


@app.route("/upload", methods=["POST"])
def upload():
    global pdf_chunks, pdf_nome

    if "pdf" not in request.files:
        return jsonify({"erro": "Nenhum arquivo enviado."}), 400

    arquivo = request.files["pdf"]
    if arquivo.filename == "":
        return jsonify({"erro": "Nome de arquivo vazio."}), 400

    if not arquivo.filename.lower().endswith(".pdf"):
        return jsonify({"erro": "Apenas arquivos PDF são aceitos."}), 400

    nome_seguro = secure_filename(arquivo.filename)
    caminho = os.path.join(app.config["UPLOAD_FOLDER"], nome_seguro)
    arquivo.save(caminho)

    texto = extrair_texto_pdf(caminho)
    if not texto:
        return jsonify({"erro": "Não foi possível extrair texto do PDF."}), 400

    pdf_chunks = dividir_em_chunks(texto)
    pdf_nome = arquivo.filename

    return jsonify({"mensagem": f"PDF '{pdf_nome}' carregado com sucesso!", "chunks": len(pdf_chunks)})


@app.route("/perguntar", methods=["POST"])
def perguntar():
    if not pdf_chunks:
        return jsonify({"erro": "Nenhum PDF carregado ainda."}), 400

    dados = request.get_json()
    pergunta = dados.get("pergunta", "").strip()
    if not pergunta:
        return jsonify({"erro": "Pergunta vazia."}), 400

    relevantes = buscar_chunks_relevantes(pergunta, pdf_chunks)
    contexto = "\n\n---\n\n".join(relevantes)
    resposta = responder(pergunta, contexto)

    return jsonify({"resposta": resposta})


@app.route("/resetar", methods=["POST"])
def resetar():
    global pdf_chunks, pdf_nome
    pdf_chunks = []
    pdf_nome = ""
    return jsonify({"mensagem": "PDF removido."})


if __name__ == "__main__":
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    app.run(debug=True, port=5000)
