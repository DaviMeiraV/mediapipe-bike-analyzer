# Bike Pose Analyzer

Você tirou uma foto de alguém pedalando e quer saber se a postura tá certa? Esse programa analisa a foto, marca os pontos do corpo (ombro, quadril, joelho...) e calcula o **ângulo do tronco** — o quanto a pessoa tá inclinada pra frente na bike.

---

## Antes de começar — o que você precisa instalar

### 1. Python

Baixe em [python.org/downloads](https://www.python.org/downloads/) e instale normalmente.

> Durante a instalação, marque a opção **"Add Python to PATH"** — isso é importante!

Para confirmar que deu certo, abra o terminal (PowerShell ou CMD) e rode:

```
python --version
```

Deve aparecer algo como `Python 3.11.x`. Se aparecer erro, reinicie o computador e tente de novo.

---

## Configurando o projeto (só na primeira vez)

Abra o terminal **dentro da pasta do projeto** e siga os passos abaixo.

### Passo 1 — Criar o ambiente virtual

Isso isola as dependências do projeto sem bagunçar o Python do seu computador:

```
python -m venv venv
```

### Passo 2 — Ativar o ambiente virtual

```
venv\Scripts\activate
```

Você vai ver `(venv)` aparecer no início do terminal. Isso significa que o ambiente está ativo.

> Toda vez que abrir o terminal de novo, você precisa rodar esse comando antes de usar o projeto.

### Passo 3 — Instalar as dependências

```
pip install -r requirements.txt
```

Isso instala o MediaPipe, o OpenCV e o Flask. Pode demorar alguns minutos.

---

## Rodando o projeto

Com o ambiente virtual ativo (`(venv)` no terminal), rode:

```
python app.py
```

Na **primeira vez**, vai aparecer:

```
Baixando modelo de pose pela primeira vez (~26 MB)...
Modelo baixado.
 * Running on http://127.0.0.1:5000
```

O download do modelo acontece só uma vez. Nas próximas vezes, inicia direto.

Depois abra o navegador em:

```
http://localhost:5000
```

---

## Como usar a página

1. Arraste uma foto de ciclista para a área de upload (ou clique em "Escolher arquivo")
2. Aguarde o processamento — pode levar alguns segundos
3. A página vai mostrar:
   - A foto original do lado da foto anotada com o esqueleto
   - O **ângulo do tronco** com uma classificação automática
   - Os pontos do corpo detectados com as coordenadas em pixels

---

## O que significa o ângulo do tronco?

É o ângulo entre a linha **quadril → ombro** e a horizontal. Quanto menor o ângulo, mais inclinado pra frente.

| Ângulo | O que significa | Comum em |
|--------|----------------|----------|
| Abaixo de 30° | Muito inclinado para frente | Triathlon, estrada agressivo |
| Entre 30° e 50° | Inclinação moderada | Road bike, ciclismo de estrada |
| Acima de 50° | Tronco ereto | Mountain bike, bike de lazer |

A **linha azul** na imagem é a referência horizontal. O ângulo é medido entre essa linha e o segmento que vai do quadril ao ombro.

---

## Processando várias fotos de uma vez

Se quiser analisar um lote de fotos sem usar a interface web:

1. Coloque as fotos na pasta `entrada/`
2. Rode:

```
python main.py
```

3. As imagens anotadas serão salvas na pasta `saida/`

---

## Dicas para melhores resultados

- Foto **de lado** (perfil) funciona melhor — o modelo analisa o lado esquerdo do corpo
- O corpo inteiro precisa aparecer na foto, sem ser cortado
- Boa iluminação faz diferença
- Fotos borradas ou muito escuras podem falhar

---

## Algo deu errado?

**"Nenhuma pose detectada"**
→ Tente uma foto mais nítida, com o corpo todo visível e boa iluminação.

**Erro ao instalar as dependências**
→ Verifique se o ambiente virtual está ativo (`(venv)` no terminal). Se não estiver, rode `venv\Scripts\activate` e tente de novo.

**A página não abre**
→ Confirme que o servidor está rodando (`python app.py` no terminal). Se a porta estiver ocupada, tente `http://127.0.0.1:5000`.

**"No module named..."**
→ O ambiente virtual não está ativo. Rode `venv\Scripts\activate` e depois `python app.py` de novo.
