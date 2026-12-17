"""Gera o ícone do River Strike (icon.png e icon.ico) desenhando pixel art por código.
Usa só a biblioteca padrão do Python, sem PySide6 nem imagens de terceiros."""

import os        # caminhos de arquivos
import struct    # empacota números em bytes, no formato que PNG e ICO exigem
import zlib      # compressão usada pelo PNG

TAMANHO = 256    # tamanho final do ícone, em pixels
GRADE = 16       # o desenho tem 16 x 16 "pixels grandes"
BLOCO = TAMANHO // GRADE   # cada pixel grande vira um bloco de 16 x 16 pixels reais

CORES = {        # letra -> cor RGB
    "W": (232, 241, 255),   # corpo do avião
    "Y": (255, 210, 63),    # asas amarelas
    "C": (0, 229, 255),     # cabine ciano
    "B": (0, 229, 255),     # borda ciano
}

AVIAO = [        # desenho do avião, 16 x 16 ("." é transparente, ou seja, água)
    "................",
    "................",
    ".......WW.......",
    "......WCCW......",
    "......WWWW......",
    "YYYYYYWWWWYYYYYY",
    "YYYYYYWWWWYYYYYY",
    "YYYYYYWWWWYYYYYY",
    "YYYYYYWWWWYYYYYY",
    "....YYWWWWYY....",
    ".......WW.......",
    "......WWWW......",
    ".....WWWWWW.....",
    "......W..W......",
    "................",
    "................",
]


def cor_de_fundo(gx, gy):
    """Fundo com faixas de rio alternadas, para lembrar o cenário do jogo."""
    return (10, 22, 48) if gy % 2 == 0 else (14, 30, 62)


def montar_pixels():
    """Monta a imagem inteira como bytes RGBA (vermelho, verde, azul, alfa), linha a linha."""
    saida = bytearray()                              # bytes da imagem
    for py in range(TAMANHO):                        # percorre cada linha de pixels reais
        gy = py // BLOCO                             # linha na grade de 16 x 16
        for px in range(TAMANHO):                    # percorre cada coluna de pixels reais
            gx = px // BLOCO                         # coluna na grade de 16 x 16
            cor = cor_de_fundo(gx, gy)               # começa com o fundo
            if gx == 0 or gy == 0 or gx == GRADE - 1 or gy == GRADE - 1:
                cor = CORES["B"]                     # moldura ciano nas bordas
            letra = AVIAO[gy][gx]
            if letra != ".":
                cor = CORES[letra]                   # o avião fica por cima do fundo
            saida += bytes((cor[0], cor[1], cor[2], 255))  # pixel opaco
    return bytes(saida)


def bloco_png(tipo, dados):
    """Monta um bloco do PNG: tamanho, tipo, dados e CRC."""
    crc = zlib.crc32(tipo + dados) & 0xFFFFFFFF      # soma de verificação do bloco
    return struct.pack(">I", len(dados)) + tipo + dados + struct.pack(">I", crc)


def gerar_png(largura, altura, rgba):
    """Gera os bytes de um arquivo PNG RGBA a partir dos pixels."""
    linhas = b"".join(b"\x00" + rgba[y * largura * 4:(y + 1) * largura * 4] for y in range(altura))
    cabecalho = struct.pack(">IIBBBBB", largura, altura, 8, 6, 0, 0, 0)  # 8 bits, cor com alfa
    return (b"\x89PNG\r\n\x1a\n" + bloco_png(b"IHDR", cabecalho)
            + bloco_png(b"IDAT", zlib.compress(linhas, 9)) + bloco_png(b"IEND", b""))


def gerar_ico(png):
    """Embrulha um PNG de 256 px no formato ICO, usado pelo Windows."""
    cabecalho = struct.pack("<HHH", 0, 1, 1)         # reservado, tipo ícone, uma imagem
    # largura 0 significa 256 px; 32 bits por pixel; o PNG começa logo após este cabeçalho (6 + 16)
    entrada = struct.pack("<BBBBHHII", 0, 0, 0, 0, 1, 32, len(png), 22)
    return cabecalho + entrada + png


if __name__ == "__main__":
    pasta = os.path.dirname(os.path.abspath(__file__))   # salva ao lado deste script
    assert all(len(linha) == GRADE for linha in AVIAO) and len(AVIAO) == GRADE  # confere a grade
    dados = montar_pixels()
    png = gerar_png(TAMANHO, TAMANHO, dados)
    with open(os.path.join(pasta, "icon.png"), "wb") as arq:
        arq.write(png)
    with open(os.path.join(pasta, "icon.ico"), "wb") as arq:
        arq.write(gerar_ico(png))
    print("Ícone gerado: icon.png e icon.ico")
