from io import BytesIO
from pathlib import Path
import base64

import cv2
import numpy as np
from flask import Flask, flash, redirect, render_template, request, url_for

from src.analyzers.poseAnalyzer import AnalisadorDePose
from src.io.imagemBike import anotar_imagem_em_bytes, EXTENSOES_VALIDAS

app = Flask(__name__)
app.secret_key = "troca_para_uma_chave_secreta"  # Apenas para flashes simples


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():
    arquivo = request.files.get("imagem")
    if arquivo is None or arquivo.filename == "":
        flash("Selecione uma imagem para enviar.")
        return redirect(url_for("index"))

    if Path(arquivo.filename).suffix.lower() not in EXTENSOES_VALIDAS:
        flash("Formato inválido. Use JPG, PNG, BMP ou WEBP.")
        return redirect(url_for("index"))

    arquivo_bytes = arquivo.read()
    imagem = cv2.imdecode(np.frombuffer(arquivo_bytes, np.uint8), cv2.IMREAD_COLOR)
    if imagem is None:
        flash("Não foi possível ler a imagem enviada.")
        return redirect(url_for("index"))

    with AnalisadorDePose() as analisador:
        snapshot, landmarks = analisador.processar(imagem, Path(arquivo.filename))

    if not snapshot.pose_detectada:
        flash("Pose não detectada na imagem. Tente outra foto.")
        return redirect(url_for("index"))

    resultado_bytes = anotar_imagem_em_bytes(imagem, snapshot, landmarks)
    if resultado_bytes is None:
        flash("Erro ao gerar imagem anotada.")
        return redirect(url_for("index"))

    preview_b64 = base64.b64encode(resultado_bytes).decode("ascii")
    return render_template(
        "index.html",
        resultado=preview_b64,
        angulo=f"{snapshot.angulo_tronco:.1f}",
        nome_arquivo=arquivo.filename,
    )


if __name__ == "__main__":
    app.run(debug=True)
