"""Interface web para análise de pose de ciclistas via MediaPipe."""

import base64
from pathlib import Path

import cv2
import numpy as np
from flask import Flask, jsonify, render_template, request

from src.analyzers.poseAnalyzer import AnalisadorDePose, POSE_CONNECTIONS
from src.io.imagemBike import DESLOCAMENTOS_ROTULOS

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/processar", methods=["POST"])
def processar():
    if "imagem" not in request.files:
        return jsonify({"erro": "Nenhuma imagem enviada."}), 400

    arquivo = request.files["imagem"]
    conteudo = arquivo.read()

    arr = np.frombuffer(conteudo, np.uint8)
    imagem = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if imagem is None:
        return jsonify({"erro": "Não foi possível decodificar a imagem."}), 400

    with AnalisadorDePose() as analisador:
        snapshot, landmarks = analisador.processar(imagem, Path(arquivo.filename or "upload"))

    if not snapshot.pose_detectada:
        return jsonify({"erro": "Nenhuma pose detectada. Certifique-se de que o corpo está visível na foto."}), 422

    imagem_anotada = _anotar_em_memoria(imagem, snapshot, landmarks)

    _, buffer = cv2.imencode(".jpg", imagem_anotada, [cv2.IMWRITE_JPEG_QUALITY, 90])
    img_b64 = base64.b64encode(buffer).decode("utf-8")

    return jsonify({
        "angulo_tronco": round(snapshot.angulo_tronco, 1),
        "pontos": {k: list(v) for k, v in snapshot.pontos.items()},
        "imagem_anotada": f"data:image/jpeg;base64,{img_b64}",
    })


def _anotar_em_memoria(imagem_original, snapshot, landmarks_mediapipe):
    """Anota a imagem e retorna o array (sem salvar em disco)."""
    imagem = imagem_original.copy()
    altura, largura = imagem.shape[:2]

    for i, j in POSE_CONNECTIONS:
        if i < len(landmarks_mediapipe) and j < len(landmarks_mediapipe):
            p1 = (int(landmarks_mediapipe[i].x * largura), int(landmarks_mediapipe[i].y * altura))
            p2 = (int(landmarks_mediapipe[j].x * largura), int(landmarks_mediapipe[j].y * altura))
            cv2.line(imagem, p1, p2, (80, 80, 80), 1)

    pares = [
        ("orelha", "ombro"), ("ombro", "cotovelo"), ("cotovelo", "punho"),
        ("quadril", "joelho"), ("joelho", "tornozelo"), ("tornozelo", "pe"),
    ]
    for origem, destino in pares:
        cv2.line(imagem, snapshot.pontos[origem], snapshot.pontos[destino], (255, 255, 255), 2)

    quadril = snapshot.pontos["quadril"]
    cv2.line(imagem, quadril, (quadril[0] - 120, quadril[1]), (255, 0, 0), 2)

    for nome, ponto in snapshot.pontos.items():
        dx, dy = DESLOCAMENTOS_ROTULOS.get(nome, (10, -10))
        cv2.circle(imagem, ponto, 6, (0, 255, 0), -1)
        cv2.putText(imagem, nome, (ponto[0] + dx, ponto[1] + dy),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2)

    cv2.putText(imagem, f"Angulo do tronco: {snapshot.angulo_tronco:.1f} graus",
                (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
    cv2.putText(imagem, "Linha azul = referencia horizontal",
                (20, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)

    return imagem


if __name__ == "__main__":
    app.run(debug=True, port=5000)
