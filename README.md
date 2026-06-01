# Bike Pose Analyzer — MediaPipe

Detecta a postura de ciclistas em fotos e calcula o **ângulo do tronco** automaticamente usando o Google MediaPipe.

O programa marca os pontos corporais (ombro, quadril, joelho, etc.), desenha o esqueleto sobre a imagem e mostra o ângulo que o tronco faz com a horizontal.

---

## O que você precisa ter instalado

- **Python 3.9 ou superior** — [python.org/downloads](https://www.python.org/downloads/)
- **pip** — já vem junto com o Python

Para verificar se está tudo certo, abra o terminal e rode:

```bash
python --version
pip --version
```

---

## Instalação (só uma vez)

Dentro da pasta do projeto, instale as dependências:

```bash
pip install -r requirements.txt
```

Isso vai instalar o MediaPipe, o OpenCV e o Flask. Pode demorar alguns minutos na primeira vez.

---

## Modo 1 — Interface Web (recomendado para testar)

Sobe um servidor local com uma página bonita para você arrastar fotos e ver o resultado na hora.

```bash
python app.py
```

Depois abra o navegador em:

```
http://localhost:5000
```

Arraste uma foto de ciclista (ou clique para escolher) e aguarde o processamento. A página vai mostrar:

- A imagem original lado a lado com a imagem anotada
- O **ângulo do tronco** em graus com uma classificação
- As coordenadas de cada ponto do corpo detectado

---

## Modo 2 — Linha de comando em lote

Útil para processar várias fotos de uma vez.

1. Coloque as fotos na pasta `entrada/`
2. Execute:

```bash
python main.py
```

3. As imagens anotadas serão salvas na pasta `saida/` com o sufixo `_anotada`

Exemplo de saída no terminal:

```
[OK] IMG_0110.jpg -> IMG_0110_anotada.jpg
[OK] IMG_0111.jpg -> IMG_0111_anotada.jpg
[SEM POSE] foto_borrada.jpg

Processadas com sucesso: 2/3
Saídas salvas em: C:\...\saida
```

---

## Entendendo o ângulo do tronco

O programa calcula o ângulo entre o segmento **quadril → ombro** e uma linha horizontal.

| Ângulo | Classificação | Típico em |
|--------|--------------|-----------|
| < 30°  | Muito inclinado | Triathlon, ciclismo de estrada agressivo |
| 30–50° | Moderado | Road bike, ciclismo de estrada |
| > 50°  | Ereto | Mountain bike, bike de lazer, urbana |

A **linha azul** na imagem é a referência horizontal a partir do quadril.

---

## Estrutura do projeto

```
MediaPipe/
├── app.py                  # Servidor web (Flask)
├── main.py                 # Processamento em lote
├── requirements.txt        # Dependências
├── entrada/                # Coloque suas fotos aqui (modo lote)
├── saida/                  # Resultados do modo lote
├── templates/
│   └── index.html          # Página web
└── src/
    ├── analyzers/
    │   └── poseAnalyzer.py # Detecção de pose e cálculo de ângulo
    ├── domain/
    │   └── models.py       # Estrutura de dados
    ├── io/
    │   └── imagemBike.py   # Leitura, anotação e escrita de imagens
    └── services/
        └── analiseService.py # Orquestra o processamento em lote
```

---

## Dicas para melhores resultados

- Use fotos **de lado** (perfil) do ciclista — o modelo analisa o lado esquerdo do corpo
- A pessoa deve estar **completamente visível** na foto (não cortada)
- Boa iluminação ajuda bastante
- Fotos borradas ou muito escuras podem falhar na detecção

---

## Problemas comuns

**"Nenhuma pose detectada"**
→ Tente uma foto mais nítida, com melhor iluminação, ou onde o corpo esteja mais visível.

**Erro ao instalar as dependências**
→ Certifique-se de que está usando Python 3.9+ e tente rodar `pip install --upgrade pip` antes.

**A página não abre no navegador**
→ Verifique se o servidor está rodando (`python app.py`) e tente `http://127.0.0.1:5000`.
