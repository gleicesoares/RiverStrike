# River Strike — jogo 8-bit em PySide6

Jogo de rolagem vertical: suba o rio, destrua navios, helicópteros e pontes e reabasteça nos postos antes que o tanque acabe.

## Instalação

Use apenas pacotes pip, que funcionam em instalação por usuário (sem permissão de administrador):

```
pip install --user PySide6 pytest
```

Requer Python 3.10 ou superior.

## Como executar

Na pasta do projeto:

```
python make_icon.py     (opcional: gera o ícone icon.png e icon.ico)
python main.py
```

## Controles

- Setas ← → ↑: mudam a direção do avião. A direção continua até outra seta ou até a seta para baixo.
- Seta ↓: para o avião.
- Barra de espaço: atira (no máximo 4 tiros por segundo; segure para atirar sem parar).

## Regras

- Navio: 30 pontos. Helicóptero (patrulha de lado a lado): 60 pontos. Ponte (atravessa o rio, precisa de 3 tiros): 500 pontos.
- Combustível: o tanque dura 20 segundos. Passar sobre um posto enche o tanque. Tanque vazio custa uma vida.
- Começa com 3 vidas. Bater em inimigo, ponte ou na margem custa uma vida e reposiciona o avião.
- A cada 1000 pontos o nível sobe: o cenário fica mais rápido, há mais inimigos e o rio fica mais estreito.
- O placar guarda as 5 melhores pontuações em `placar.json`. Se o arquivo estiver ausente ou corrompido, o jogo abre normalmente com placar vazio.

## Testes

```
python -m pytest
```

Os testes cobrem colisões, pontuação, combustível, dificuldade, o passo máximo de 1/60 s, a repetibilidade com semente e o placar. Eles rodam sem abrir janela, porque a lógica (`entidades.py`, `jogo.py`, `placar.py`) não importa PySide6.

## Estrutura

- `entidades.py`: avião, tiros, navios, helicópteros, pontes e postos (lógica pura).
- `jogo.py`: regras do jogo, rio, sorteios e colisões (lógica pura).
- `placar.py`: leitura e gravação do placar em JSON (lógica pura).
- `sprites.py`: desenhos 8-bit feitos com letras que representam pixels coloridos.
- `cena.py`: tela de jogo em PySide6 (desenho e teclado).
- `ui.py`: menu, fim de jogo e placar.
- `main.py`: ponto de entrada.
- `make_icon.py`: gera `icon.png` e `icon.ico` por código.
