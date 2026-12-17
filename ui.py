"""Janelas do River Strike (PySide6): menu, jogo, fim de jogo e placar."""

import os                                                                   # caminhos de arquivos

from PySide6.QtCore import Qt, Signal                                       # alinhamento e sinais
from PySide6.QtGui import QIcon                                             # ícone da janela
from PySide6.QtWidgets import (QLabel, QLineEdit, QMainWindow, QPushButton,  # widgets usados
                               QStackedWidget, QVBoxLayout, QWidget)

import placar                # lógica do placar (sem interface)
from cena import CenaJogo    # tela do jogo

PASTA = os.path.dirname(os.path.abspath(__file__))                          # pasta do projeto
CAMINHO_PLACAR = os.path.join(PASTA, "placar.json")                         # onde o placar fica

ESTILO = """
QWidget { background: #0a0e1a; color: #e6f7ff; font-family: 'Courier New'; }
QPushButton { background: #14284b; border: 2px solid #00e5ff; padding: 10px;
              font-size: 16px; font-weight: bold; }
QPushButton:hover { background: #00e5ff; color: #0a0e1a; }
QLabel#titulo { color: #00e5ff; font-size: 34px; font-weight: bold; }
QLabel#subtitulo { color: #ffd23f; font-size: 18px; font-weight: bold; }
QLineEdit { background: #14284b; border: 2px solid #ffd23f; padding: 8px; font-size: 16px; }
"""


class TelaMenu(QWidget):
    """Menu inicial com os botões JOGAR, PLACAR e SAIR."""

    ao_jogar = Signal()     # emitido ao clicar em JOGAR
    ao_placar = Signal()    # emitido ao clicar em PLACAR
    ao_sair = Signal()      # emitido ao clicar em SAIR

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)                    # empilha os elementos verticalmente
        layout.setAlignment(Qt.AlignCenter)
        titulo = QLabel("RIVER STRIKE")
        titulo.setObjectName("titulo")
        titulo.setAlignment(Qt.AlignCenter)
        subtitulo = QLabel("")
        subtitulo.setObjectName("subtitulo")
        subtitulo.setAlignment(Qt.AlignCenter)
        layout.addWidget(titulo)
        layout.addWidget(subtitulo)
        layout.addSpacing(30)                         # espaço entre o título e os botões
        for texto, sinal in (("JOGAR", self.ao_jogar), ("PLACAR", self.ao_placar), ("SAIR", self.ao_sair)):
            botao = QPushButton(texto)
            botao.setFixedWidth(260)
            botao.clicked.connect(sinal.emit)         # ao clicar, emite o sinal correspondente
            layout.addWidget(botao, 0, Qt.AlignHCenter)


class TelaFim(QWidget):
    """Tela de fim de jogo: mostra a pontuação e, se couber no top 5, pede o nome."""

    ao_salvar = Signal(str, int)   # nome digitado e pontos
    ao_voltar = Signal()           # volta ao menu

    def __init__(self):
        super().__init__()
        self.pontos = 0
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        titulo = QLabel("FIM DE JOGO")
        titulo.setObjectName("titulo")
        titulo.setAlignment(Qt.AlignCenter)
        self.lbl_pontos = QLabel("")
        self.lbl_pontos.setObjectName("subtitulo")
        self.lbl_pontos.setAlignment(Qt.AlignCenter)
        self.lbl_info = QLabel("Digite seu nome para entrar no placar:")
        self.lbl_info.setAlignment(Qt.AlignCenter)
        self.campo = QLineEdit()                      # campo para o nome
        self.campo.setMaxLength(12)                   # nome com no máximo 12 letras
        self.campo.setAlignment(Qt.AlignCenter)
        self.campo.setFixedWidth(260)
        self.campo.returnPressed.connect(self._confirmar)   # Enter também salva
        self.btn_salvar = QPushButton("SALVAR")
        self.btn_salvar.setFixedWidth(260)
        self.btn_salvar.clicked.connect(self._confirmar)
        self.btn_menu = QPushButton("MENU")
        self.btn_menu.setFixedWidth(260)
        self.btn_menu.clicked.connect(self.ao_voltar.emit)
        for widget in (titulo, self.lbl_pontos, self.lbl_info, self.campo, self.btn_salvar, self.btn_menu):
            layout.addWidget(widget, 0, Qt.AlignHCenter)

    def preparar(self, pontos, lista_atual):
        """Atualiza a tela com a pontuação final e mostra o campo de nome só se couber no placar."""
        self.pontos = pontos
        self.lbl_pontos.setText(f"PONTOS: {pontos}")
        entra = placar.qualifica(lista_atual, pontos)
        self.lbl_info.setVisible(entra)
        self.campo.setVisible(entra)
        self.btn_salvar.setVisible(entra)
        if entra:
            self.campo.setText("")
            self.campo.setFocus()

    def _confirmar(self):
        """Envia o nome (ou ANON, se estiver vazio) junto com a pontuação."""
        nome = self.campo.text().strip() or "ANON"
        self.ao_salvar.emit(nome, self.pontos)


class TelaPlacar(QWidget):
    """Mostra as 5 melhores pontuações."""

    ao_voltar = Signal()

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        titulo = QLabel("PLACAR")
        titulo.setObjectName("titulo")
        titulo.setAlignment(Qt.AlignCenter)
        self.lbl_lista = QLabel("")
        self.lbl_lista.setObjectName("subtitulo")
        self.lbl_lista.setAlignment(Qt.AlignCenter)
        btn_menu = QPushButton("MENU")
        btn_menu.setFixedWidth(260)
        btn_menu.clicked.connect(self.ao_voltar.emit)
        layout.addWidget(titulo, 0, Qt.AlignHCenter)
        layout.addSpacing(20)
        layout.addWidget(self.lbl_lista, 0, Qt.AlignHCenter)
        layout.addSpacing(20)
        layout.addWidget(btn_menu, 0, Qt.AlignHCenter)

    def mostrar(self, lista):
        """Preenche a tela com as linhas do placar."""
        if not lista:
            self.lbl_lista.setText("Nenhuma pontuação ainda.")
            return
        linhas = [f"{i + 1}. {r['nome']:<12} {r['pontos']:>6}" for i, r in enumerate(lista)]
        self.lbl_lista.setText("\n".join(linhas))


class JanelaPrincipal(QMainWindow):
    """Janela que troca entre as telas do jogo."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("River Strike")
        self.setWindowIcon(QIcon(os.path.join(PASTA, "icon.png")))   # ícone do jogo
        self.resize(440, 680)
        self.setMinimumSize(360, 520)
        self.pilha = QStackedWidget()                 # guarda as telas e mostra uma por vez
        self.setCentralWidget(self.pilha)
        self.tela_menu = TelaMenu()
        self.cena = CenaJogo()
        self.tela_fim = TelaFim()
        self.tela_placar = TelaPlacar()
        for tela in (self.tela_menu, self.cena, self.tela_fim, self.tela_placar):
            self.pilha.addWidget(tela)
        # ligações entre os sinais das telas e as ações da janela
        self.tela_menu.ao_jogar.connect(self._jogar)
        self.tela_menu.ao_placar.connect(self._mostrar_placar)
        self.tela_menu.ao_sair.connect(self.close)
        self.cena.fim_de_jogo.connect(self._fim)
        self.tela_fim.ao_salvar.connect(self._salvar)
        self.tela_fim.ao_voltar.connect(self._menu)
        self.tela_placar.ao_voltar.connect(self._menu)
        self.setStyleSheet(ESTILO)

    def _menu(self):
        self.pilha.setCurrentWidget(self.tela_menu)

    def _jogar(self):
        self.pilha.setCurrentWidget(self.cena)
        self.cena.iniciar()

    def _fim(self, pontos):
        self.tela_fim.preparar(pontos, placar.carregar(CAMINHO_PLACAR))
        self.pilha.setCurrentWidget(self.tela_fim)

    def _salvar(self, nome, pontos):
        lista = placar.carregar(CAMINHO_PLACAR)
        lista = placar.inserir(lista, nome, pontos)
        placar.salvar(lista, CAMINHO_PLACAR)
        self._mostrar_placar()

    def _mostrar_placar(self):
        self.tela_placar.mostrar(placar.carregar(CAMINHO_PLACAR))
        self.pilha.setCurrentWidget(self.tela_placar)
