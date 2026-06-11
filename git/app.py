from flask import Flask, render_template, request
import sqlite3
import PyPDF2
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
TXT_FOLDER = "txts"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(TXT_FOLDER, exist_ok=True)

# Criar banco e tabela
conexao = sqlite3.connect("dados_projeto.db")
cursor = conexao.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS documentos(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_arquivo TEXT,
    conteudo TEXT
)
""")

conexao.commit()
conexao.close()


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():

    arquivo = request.files["pdf"]

    if arquivo.filename == "":
        return "Nenhum arquivo selecionado."

    caminho_pdf = os.path.join(
        UPLOAD_FOLDER,
        arquivo.filename
    )

    arquivo.save(caminho_pdf)

    texto_completo = ""

    with open(caminho_pdf, "rb") as pdf:
        leitor = PyPDF2.PdfReader(pdf)

        for pagina in leitor.pages:
            texto = pagina.extract_text()

            if texto:
                texto_completo += texto + "\n"

    caminho_txt = os.path.join(
        TXT_FOLDER,
        arquivo.filename.replace(".pdf", ".txt")
    )

    with open(caminho_txt, "w", encoding="utf-8") as txt:
        txt.write(texto_completo)

    conexao = sqlite3.connect("dados_projeto.db")
    cursor = conexao.cursor()

    cursor.execute("""
    INSERT INTO documentos(nome_arquivo, conteudo)
    VALUES (?, ?)
    """, (arquivo.filename, texto_completo))

    conexao.commit()
    conexao.close()

    return f"""
    <h2>PDF processado com sucesso!</h2>

    <p><strong>Arquivo:</strong> {arquivo.filename}</p>

    <p>
    O texto foi salvo no banco de dados e
    um arquivo TXT foi criado.
    </p>

    <a href="/">Voltar</a>
    """


if __name__ == "__main__":
    app.run(debug=True)