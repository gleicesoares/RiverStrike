"""Entidades do River Strike: avião, tiros, navios, helicópteros, pontes e postos.
Não importa Flet nem PySide6: é lógica pura, testável sem abrir janela."""

import sprites  # usa só as dimensões dos desenhos (sprites.py não depende de interface)


def colidem(a, b):
    """Retorna True se os retângulos a e b se sobrepõem.
    Cada retângulo é uma tupla (x, y, largura, altura), com (x, y) no canto superior esquerdo."""
    ax, ay, aw, ah = a                                     # desempacota o primeiro retângulo
    bx, by, bw, bh = b                                     # desempacota o segundo retângulo
    # há sobreposição se nenhum dos dois estiver totalmente à esquerda, à direita, acima ou abaixo
    return ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah


class Entidade:
    """Base de todos os objetos com posição, tamanho e estado de vida."""

    pontos = 0  # pontos que o objeto vale quando é destruído

    def __init__(self, x, y, largura, altura):
        self.x = x                # posição horizontal do canto superior esquerdo
        self.y = y                # posição vertical do canto superior esquerdo
        self.largura = largura    # largura em unidades lógicas
        self.altura = altura      # altura em unidades lógicas
        self.viva = True          # False quando o objeto foi destruído ou saiu da tela

    def retangulo(self):
        """Caixa de colisão atual da entidade."""
        return (self.x, self.y, self.largura, self.altura)

    def colide_com(self, outra):
        """Testa se esta entidade colide com outra."""
        return colidem(self.retangulo(), outra.retangulo())


class Aviao(Entidade):
    """O avião do jogador, controlado pelas setas."""

    VELOCIDADE = 180.0  # unidades lógicas por segundo

    def __init__(self, x, y):
        largura, altura = sprites.tamanho("aviao")          # tamanho vem do desenho
        super().__init__(x, y, largura, altura)
        self.vx = 0.0               # direção horizontal: -1 esquerda, 0 parado, 1 direita
        self.vy = 0.0               # direção vertical: -1 sobe, 0 parado
        self.invulneravel = 0.0     # segundos restantes em que o avião não perde vida

    def definir_direcao(self, tecla):
        """Muda a direção conforme a seta. A direção continua até outra seta ou até a seta para baixo."""
        if tecla == "esquerda":
            self.vx, self.vy = -1.0, 0.0
        elif tecla == "direita":
            self.vx, self.vy = 1.0, 0.0
        elif tecla == "cima":
            self.vx, self.vy = 0.0, -1.0
        elif tecla == "baixo":           # a seta para baixo para o avião
            self.vx, self.vy = 0.0, 0.0

    def mover(self, dt, largura_area, altura_area):
        """Move o avião por dt segundos, sem deixá-lo sair da área de jogo."""
        self.x += self.vx * self.VELOCIDADE * dt
        self.y += self.vy * self.VELOCIDADE * dt
        # limita o X dentro da área horizontal
        self.x = min(max(self.x, 0), largura_area - self.largura)
        # limita o Y: fica entre 60 e a borda de baixo, com folga
        self.y = min(max(self.y, 60), altura_area - self.altura - 60)


class Tiro(Entidade):
    """Projétil disparado pelo avião, que sobe em linha reta."""

    VELOCIDADE = 420.0  # unidades lógicas por segundo

    def __init__(self, x_centro, y):
        super().__init__(x_centro - 2, y - 10, 4, 10)  # tiro fino, centrado no x informado

    def mover(self, dt):
        """Sobe o tiro e o desativa quando sai pelo topo."""
        self.y -= self.VELOCIDADE * dt
        if self.y + self.altura < 0:
            self.viva = False


class Navio(Entidade):
    """Navio que desce pelo rio. Vale 30 pontos."""

    pontos = 30

    def __init__(self, x, y):
        largura, altura = sprites.tamanho("navio")
        super().__init__(x, y, largura, altura)
        self.fracao = 0.5  # posição relativa dentro do rio: 0 = margem esquerda, 1 = direita


class Helicoptero(Entidade):
    """Helicóptero que patrulha de um lado a outro da tela. Vale 60 pontos."""

    pontos = 60
    VELOCIDADE = 70.0  # unidades lógicas por segundo, na horizontal

    def __init__(self, x, y, direcao=1):
        largura, altura = sprites.tamanho("helicoptero")
        super().__init__(x, y, largura, altura)
        self.direcao = direcao  # 1 vai para a direita, -1 para a esquerda

    def mover_horizontal(self, dt, largura_area):
        """Anda na horizontal e inverte o sentido nas bordas da tela."""
        self.x += self.direcao * self.VELOCIDADE * dt
        if self.x < 0:                                   # bateu na borda esquerda
            self.x, self.direcao = 0, 1
        if self.x + self.largura > largura_area:         # bateu na borda direita
            self.x, self.direcao = largura_area - self.largura, -1


class Ponte(Entidade):
    """Ponte que atravessa o rio de margem a margem. Precisa de 3 tiros. Vale 500 pontos."""

    pontos = 500

    def __init__(self, x, y, largura):
        super().__init__(x, y, largura, 16)  # a largura é ajustada ao rio a cada passo
        self.vida = 3                         # quantidade de tiros que ainda aguenta


class Posto(Entidade):
    """Posto de combustível na margem do rio. Não é destruído: reabastece ao ser tocado."""

    def __init__(self, x, y):
        largura, altura = sprites.tamanho("posto")
        super().__init__(x, y, largura, altura)
