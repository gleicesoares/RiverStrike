"""Testes dos desenhos 8-bit: todas as linhas do mesmo tamanho e cores válidas."""

import sprites


def test_todas_as_linhas_tem_o_mesmo_tamanho():
    for nome, linhas in sprites.DESENHOS.items():
        assert len({len(linha) for linha in linhas}) == 1, nome


def test_todas_as_letras_tem_cor_na_paleta():
    for nome, linhas in sprites.DESENHOS.items():
        for linha in linhas:
            for letra in linha:
                assert letra == "." or letra in sprites.PALETA, (nome, letra)


def test_pixels_e_tamanho_coerentes():
    largura, altura = sprites.tamanho("aviao")
    for x, y, cor in sprites.pixels("aviao"):
        assert 0 <= x < largura and 0 <= y < altura
        assert cor.startswith("#")
