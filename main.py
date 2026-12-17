"""Ponto de entrada do River Strike: cria a aplicação e abre a janela."""

import sys                                   # argumentos e saída do programa

from PySide6.QtWidgets import QApplication   # aplicação Qt

from ui import JanelaPrincipal               # janela principal do jogo


def main():
    """Cria a aplicação, mostra a janela e roda o laço de eventos até fechar."""
    app = QApplication(sys.argv)             # inicia o Qt
    janela = JanelaPrincipal()               # cria a janela com o menu
    janela.show()                            # mostra a janela na tela
    sys.exit(app.exec())                     # roda até o jogador fechar


if __name__ == "__main__":                   # só executa se o arquivo for rodado diretamente
    main()
