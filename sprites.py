"""Desenhos 8-bit feitos por código. Cada letra é um pixel de uma cor; ponto é transparente.
Este módulo não importa nenhuma biblioteca gráfica: só descreve os pixels."""

ESCALA = 2  # cada pixel do desenho vira um quadrado de 2 x 2 unidades lógicas

PALETA = {           # letra -> cor em hexadecimal
    "X": "#e8f1ff",  # corpo do avião
    "a": "#ffd23f",  # asas amarelas
    "C": "#00e5ff",  # cabine ciano
    "M": "#8a9bb5",  # casco do navio
    "R": "#ff4d6d",  # convés vermelho
    "W": "#ffffff",  # branco
    "T": "#c0c8d8",  # hélices do helicóptero
    "H": "#3ddc84",  # cabine do helicóptero
    "G": "#2e8b57",  # borda do posto de combustível
    "Y": "#ffd23f",  # símbolo de combustível
}

AVIAO = [            # 11 x 11 pixels, visto de cima
    "....XXX....",
    "....XCX....",
    "...XXXXX...",
    "aaaaXXXaaaa",
    "aaaaXXXaaaa",
    "aaaaXXXaaaa",
    "...XXXXX...",
    "....XXX....",
    ".....X.....",
    "....XXX....",
    "...XXXXX...",
]

NAVIO = [            # 12 x 8 pixels
    "....WWWW....",
    "...MMMMMM...",
    "...MRRRRM...",
    "...MMMMMM...",
    "..MMMMMMMM..",
    "..MMMMMMMM..",
    "...MMMMMM...",
    "....MMMM....",
]

HELICOPTERO = [      # 12 x 8 pixels
    "TTTTTTTTTTTT",
    ".....HH.....",
    "...HHHHHH...",
    "...HHHHHH...",
    "...HHHHHH...",
    ".....HH.....",
    "......T.....",
    "....TTT.....",
]

POSTO = [            # 10 x 10 pixels: bomba de combustível
    "GGGGGGGGGG",
    "GWWWWWWWWG",
    "GWYYYYYYWG",
    "GWYWWWWYWG",
    "GWYWYYWYWG",
    "GWYWYYWYWG",
    "GWYWWWWYWG",
    "GWYYYYYYWG",
    "GWWWWWWWWG",
    "GGGGGGGGGG",
]

DESENHOS = {"aviao": AVIAO, "navio": NAVIO, "helicoptero": HELICOPTERO, "posto": POSTO}


def tamanho(nome):
    """Devolve (largura, altura) do desenho em unidades lógicas."""
    linhas = DESENHOS[nome]                       # lista de linhas do desenho
    return len(linhas[0]) * ESCALA, len(linhas) * ESCALA


def pixels(nome):
    """Devolve (deslocamento_x, deslocamento_y, cor) de cada pixel colorido do desenho."""
    lista = []                                    # resultado
    for numero_linha, linha in enumerate(DESENHOS[nome]):
        for numero_coluna, letra in enumerate(linha):
            if letra != ".":                      # ponto = sem pixel
                lista.append((numero_coluna * ESCALA, numero_linha * ESCALA, PALETA[letra]))
    return lista
