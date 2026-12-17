"""Tela de jogo (PySide6): desenha o rio, os objetos e o painel, e lê o teclado."""

from PySide6.QtCore import QElapsedTimer, QRectF, Qt, QTimer, Signal   # tempo, retângulos, eventos
from PySide6.QtGui import QColor, QFont, QPainter                      # cores, fontes, pincel
from PySide6.QtWidgets import QWidget                                  # base de widgets

import sprites                                                          # desenhos 8-bit
from jogo import Jogo, LARGURA, ALTURA, COMBUSTIVEL_MAXIMO              # regras do jogo

COR_AGUA_1 = QColor("#1747a6")       # faixa de água clara
COR_AGUA_2 = QColor("#1d55c4")       # faixa de água escura
COR_MARGEM_1 = QColor("#1e6b2e")     # margem (grama) clara
COR_MARGEM_2 = QColor("#17561f")     # margem (grama) escura
COR_PONTE = QColor("#8c8c8c")        # ponte inteira
COR_PONTE_DANO = QColor("#b35c2e")   # ponte danificada
COR_TABUA = QColor("#4d4d4d")        # frestas entre as tábuas da ponte
COR_TIRO = QColor("#fff27a")         # cor dos tiros
COR_HUD = QColor("#00e5ff")          # cor do painel
COR_FUNDO = QColor("#000000")        # fundo fora da área de jogo

TECLAS = {                           # tecla do Qt -> nome usado pelo jogo
    Qt.Key_Left: "esquerda",
    Qt.Key_Right: "direita",
    Qt.Key_Up: "cima",
    Qt.Key_Down: "baixo",
}


class CenaJogo(QWidget):
    """Widget que mostra a partida e converte o teclado em ações do jogo."""

    fim_de_jogo = Signal(int)   # emitido com a pontuação final quando as vidas acabam

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFocusPolicy(Qt.StrongFocus)          # aceita o teclado
        self.jogo = None                             # partida atual (None antes de começar)
        self.atirando = False                        # True enquanto a barra de espaço está apertada
        self.relogio = QElapsedTimer()               # mede o tempo entre quadros
        self.timer = QTimer(self)                    # dispara um quadro a cada ~16 ms
        self.timer.setInterval(16)                   # ~60 quadros por segundo
        self.timer.timeout.connect(self._quadro)     # a cada disparo, atualiza o jogo

    def iniciar(self, semente=None):
        """Começa uma nova partida (a semente é opcional, para testes repetíveis)."""
        self.jogo = Jogo(semente)
        self.atirando = False
        self.relogio.start()
        self.timer.start()
        self.setFocus()                              # garante que as teclas cheguem aqui
        self.update()

    # ----- teclado -----

    def keyPressEvent(self, evento):
        """Converte a tecla apertada em direção ou tiro."""
        tecla = evento.key()
        if self.jogo is None:
            super().keyPressEvent(evento)
            return
        if tecla in TECLAS:
            self.jogo.mudar_direcao(TECLAS[tecla])
        elif tecla == Qt.Key_Space:
            self.atirando = True
        else:
            super().keyPressEvent(evento)

    def keyReleaseEvent(self, evento):
        """Para de atirar quando a barra de espaço é solta."""
        if evento.key() == Qt.Key_Space and not evento.isAutoRepeat():
            self.atirando = False
        else:
            super().keyReleaseEvent(evento)

    # ----- laço de jogo -----

    def _quadro(self):
        """Chamado a cada ~16 ms: avança o tempo, atualiza o jogo e redesenha."""
        if self.jogo is None:
            return
        dt = min(self.relogio.restart() / 1000.0, 0.25)   # segundos desde o último quadro
        if self.jogo.estado == "jogando":
            if self.atirando:
                self.jogo.atirar()                        # o próprio limite de 4 por segundo é checado no jogo
            self.jogo.atualizar(dt)
        self.update()                                     # pede um novo desenho
        if self.jogo.estado == "fim":
            self.timer.stop()
            self.atirando = False
            self.fim_de_jogo.emit(self.jogo.pontos)

    # ----- desenho -----

    def paintEvent(self, evento):
        """Desenha tudo em coordenadas lógicas, ajustadas ao tamanho da janela."""
        pintor = QPainter(self)
        pintor.fillRect(self.rect(), COR_FUNDO)
        if self.jogo is None:
            pintor.end()
            return
        # escala a área lógica (400x600) para caber no widget, mantendo a proporção
        escala = min(self.width() / LARGURA, self.height() / ALTURA)
        pintor.translate((self.width() - LARGURA * escala) / 2, (self.height() - ALTURA * escala) / 2)
        pintor.scale(escala, escala)
        self._desenhar_rio(pintor)
        self._desenhar_objetos(pintor)
        self._desenhar_painel(pintor)
        pintor.end()

    def _desenhar_rio(self, pintor):
        """Desenha o rio em faixas horizontais alternadas, que descem com a rolagem."""
        pintor.setPen(Qt.NoPen)
        faixa = 12                                       # altura de cada faixa em pixels
        desloc = self.jogo.rolagem % faixa               # deslocamento fino da rolagem
        numero_base = int(self.jogo.rolagem // faixa)    # quantas faixas o rio já desceu
        for k in range(-1, ALTURA // faixa + 2):
            y = k * faixa + desloc                       # posição vertical desta faixa
            # a cor depende da faixa no mundo, então a textura acompanha o rio
            par = (k - numero_base) % 2
            esquerda, direita = self.jogo.margens(y)
            pintor.fillRect(QRectF(0, y, esquerda, faixa), COR_MARGEM_1 if par == 0 else COR_MARGEM_2)
            pintor.fillRect(QRectF(direita, y, LARGURA - direita, faixa), COR_MARGEM_1 if par == 0 else COR_MARGEM_2)
            pintor.fillRect(QRectF(esquerda, y, direita - esquerda, faixa), COR_AGUA_1 if par == 0 else COR_AGUA_2)

    def _sprite(self, pintor, nome, x, y):
        """Desenha um desenho 8-bit pixel a pixel na posição (x, y)."""
        for dx, dy, cor in sprites.pixels(nome):
            pintor.fillRect(QRectF(x + dx, y + dy, sprites.ESCALA, sprites.ESCALA), QColor(cor))

    def _desenhar_objetos(self, pintor):
        """Desenha postos, pontes, navios, helicópteros, tiros e o avião."""
        j = self.jogo
        for posto in j.postos:
            self._sprite(pintor, "posto", posto.x, posto.y)
        for ponte in j.pontes:
            cor = COR_PONTE if ponte.vida == 3 else COR_PONTE_DANO   # muda de cor ao ser danificada
            pintor.fillRect(QRectF(ponte.x, ponte.y, ponte.largura, ponte.altura), cor)
            for x in range(int(ponte.x), int(ponte.x + ponte.largura), 12):   # frestas entre tábuas
                pintor.fillRect(QRectF(x, ponte.y, 2, ponte.altura), COR_TABUA)
        for navio in j.navios:
            self._sprite(pintor, "navio", navio.x, navio.y)
        for heli in j.helicopteros:
            self._sprite(pintor, "helicoptero", heli.x, heli.y)
        for tiro in j.tiros:
            pintor.fillRect(QRectF(tiro.x, tiro.y, tiro.largura, tiro.altura), COR_TIRO)
        # o avião pisca enquanto está invulnerável
        piscando = j.aviao.invulneravel > 0 and int(j.tempo * 10) % 2 == 0
        if not piscando:
            self._sprite(pintor, "aviao", j.aviao.x, j.aviao.y)

    def _desenhar_painel(self, pintor):
        """Desenha pontos, vidas, nível e a barra de combustível."""
        j = self.jogo
        fonte = QFont("Courier New", 10)
        fonte.setBold(True)
        fonte.setStyleHint(QFont.Monospace)
        pintor.setFont(fonte)
        pintor.setPen(COR_HUD)
        pintor.drawText(8, 18, f"PONTOS {j.pontos:05d}")
        pintor.drawText(LARGURA - 130, 18, "VIDAS " + "#" * j.vidas)   # um # por vida
        pintor.drawText(LARGURA - 130, 36, f"NIVEL {j.nivel()}")
        # barra de combustível: verde, vira vermelha quando está quase vazia
        pintor.setPen(Qt.NoPen)
        pintor.fillRect(QRectF(8, 26, 150, 8), QColor("#222222"))
        fracao = max(0.0, j.combustivel / COMBUSTIVEL_MAXIMO)
        cor = QColor("#ff4d6d") if fracao < 0.3 else QColor("#7CFC00")
        pintor.fillRect(QRectF(8, 26, 150 * fracao, 8), cor)
        pintor.setPen(COR_HUD)
        pintor.drawText(166, 35, "COMB.")
