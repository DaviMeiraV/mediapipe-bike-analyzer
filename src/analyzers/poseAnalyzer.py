"""Detecção de pose e cálculo de ângulos via MediaPipe Tasks API."""

import math
import urllib.request
from pathlib import Path

import cv2
import mediapipe as mp

from src.domain.models import SnapshotPostural

_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/"
    "pose_landmarker/pose_landmarker_heavy/float16/latest/pose_landmarker_heavy.task"
)
_MODEL_PATH = Path(__file__).resolve().parent.parent.parent / "pose_landmarker_heavy.task"

# Índices dos landmarks (mesmos do enum antigo PoseLandmark)
_MAPEAMENTO = {
    "orelha":    7,
    "ombro":     11,
    "cotovelo":  13,
    "punho":     15,
    "quadril":   23,
    "joelho":    25,
    "tornozelo": 27,
    "pe":        31,
}

# Conexões do esqueleto BlazePose (33 landmarks)
POSE_CONNECTIONS = frozenset([
    (0, 1), (1, 2), (2, 3), (3, 7), (0, 4), (4, 5), (5, 6), (6, 8),
    (9, 10), (11, 12), (11, 13), (13, 15), (15, 17), (15, 19), (15, 21),
    (17, 19), (12, 14), (14, 16), (16, 18), (16, 20), (16, 22), (18, 20),
    (11, 23), (12, 24), (23, 24), (23, 25), (24, 26), (25, 27), (26, 28),
    (27, 29), (28, 30), (29, 31), (30, 32), (27, 31), (28, 32),
])


def _garantir_modelo():
    if not _MODEL_PATH.exists():
        print("Baixando modelo de pose pela primeira vez (~26 MB)...")
        urllib.request.urlretrieve(_MODEL_URL, _MODEL_PATH)
        print("Modelo baixado.")


class AnalisadorDePose:
    """Detecta pontos corporais e calcula o ângulo do tronco."""

    def __init__(self):
        _garantir_modelo()
        options = mp.tasks.vision.PoseLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=str(_MODEL_PATH)),
            running_mode=mp.tasks.vision.RunningMode.IMAGE,
            num_poses=1,
        )
        self._landmarker = mp.tasks.vision.PoseLandmarker.create_from_options(options)

    def processar(self, imagem_bgr, caminho) -> tuple[SnapshotPostural, object]:
        """Retorna (snapshot, landmarks). landmarks é None se não detectar pose."""
        snapshot = SnapshotPostural(caminho_imagem=caminho)

        imagem_rgb = cv2.cvtColor(imagem_bgr, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=imagem_rgb)
        resultado = self._landmarker.detect(mp_image)

        if not resultado.pose_landmarks:
            return snapshot, None

        altura, largura = imagem_bgr.shape[:2]
        landmarks = resultado.pose_landmarks[0]

        snapshot.pontos = self._extrair_pontos(landmarks, largura, altura)
        snapshot.angulo_tronco = self._angulo_com_horizontal(
            snapshot.pontos["quadril"],
            snapshot.pontos["ombro"],
        )
        snapshot.pose_detectada = True

        return snapshot, landmarks

    @staticmethod
    def _extrair_pontos(landmarks, largura: int, altura: int) -> dict:
        return {
            nome: (int(landmarks[idx].x * largura), int(landmarks[idx].y * altura))
            for nome, idx in _MAPEAMENTO.items()
        }

    @staticmethod
    def _angulo_com_horizontal(ponto_inicial: tuple, ponto_final: tuple) -> float:
        dx = ponto_final[0] - ponto_inicial[0]
        dy = ponto_final[1] - ponto_inicial[1]
        if dx == 0:
            return 90.0
        angulo = abs(math.degrees(math.atan2(dy, dx)))
        return 180 - angulo if angulo > 90 else angulo

    def fechar(self):
        self._landmarker.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.fechar()