"""Regras do River Strike: pontos, vidas, combustível, rio, inimigos e colisões.
Este módulo NÃO importa PySide6: pode ser testado sem abrir nenhuma janela."""

import math      # funções matemáticas, usadas para desenhar o rio como uma curva senoidal
import random    # sorteios de inimigos; com semente fixa os testes ficam repetíveis

from entidades import Aviao, Tiro, Navio, Helicoptero, Ponte, Posto  # tipos de objetos

LARGURA = 400                  # largura da área de jogo (unidades lógicas)
ALTURA = 600                   # altura da área de jogo (unidades lógicas)
VIDAS_INICIAIS = 3             # vidas no começo da partida
COMBUSTIVEL_MAXIMO = 20.0      # segundos de combustível com o tanque cheio
INTERVALO_TIRO = 0.25          # segundos entre dois tiros (4 tiros por segundo)
TEMPO_INVULNERAVEL = 1.5       # segundos sem perder vida depois de um acidente
PASSO_MAXIMO = 1 / 60          # maior passo da simulação: nenhum objeto atravessa outro
PONTOS_POR_NIVEL = 1000        # a cada quantos pontos a dificuldade sobe


class Jogo:
    """Estado completo de uma partida."""

    def __init__(self, semente=None):
        self.rng = random.Random(semente)        # gerador de sorteios (semente opcional)
        self.estado = "jogando"                  # "jogando" ou "fim"
        self.pontos = 0                          # pontuação da partida
        self.vidas = VIDAS_INICIAIS              # vidas restantes
        self.combustivel = COMBUSTIVEL_MAXIMO    # combustível restante, em segundos
        self.rolagem = 0.0                       # distância total percorrida pelo rio
        self.tempo = 0.0                         # tempo total de jogo, em segundos
        self.ultimo_tiro = -1.0                  # instante do último tiro disparado
        self.aviao = Aviao(0, ALTURA - 100)      # avião começa embaixo
        self.aviao.x = LARGURA / 2 - self.aviao.largura / 2  # e centralizado
        self.navios = []                         # navios ativos
        self.helicopteros = []                   # helicópteros ativos
        self.pontes = []                         # pontes ativas
        self.postos = []                         # postos de combustível ativos
        self.tiros = []                          # tiros em voo
        # contagem regressiva até o próximo sorteio de cada tipo de objeto
        self.espera = {"navio": 1.0, "helicoptero": 3.0, "ponte": 8.0, "posto": 4.0}

    # ----- consultas (não alteram o estado) -----

    def nivel(self):
        """Nível de dificuldade: sobe a cada 1000 pontos."""
        return self.pontos // PONTOS_POR_NIVEL + 1

    def velocidade_rolagem(self):
        """Quantos pixels lógicos por segundo o rio desce; cresce com o nível."""
        return 90.0 + 15.0 * (self.nivel() - 1)

    def centro_rio(self, y):
        """Posição horizontal do centro do rio na altura y da tela.
        O rio é uma curva senoidal presa ao mundo, por isso depende da rolagem."""
        return LARGURA / 2 + 60 * math.sin((y - self.rolagem) / 90)

    def largura_rio(self):
        """Largura do rio: diminui conforme o nível sobe, com um mínimo de 130."""
        return max(130.0, 240.0 - 20.0 * (self.nivel() - 1))

    def margens(self, y):
        """Devolve (margem_esquerda, margem_direita) do rio na altura y."""
        centro = self.centro_rio(y)
        metade = self.largura_rio() / 2
        return centro - metade, centro + metade

    # ----- ações do jogador -----

    def mudar_direcao(self, tecla):
        """Repassa a seta pressionada para o avião."""
        if self.estado == "jogando":
            self.aviao.definir_direcao(tecla)

    def atirar(self):
        """Cria um tiro se o intervalo mínimo entre tiros já passou."""
        if self.estado != "jogando":
            return
        if self.tempo - self.ultimo_tiro < INTERVALO_TIRO:   # ainda em recarga
            return
        self.ultimo_tiro = self.tempo
        self.tiros.append(Tiro(self.aviao.x + self.aviao.largura / 2, self.aviao.y))

    # ----- simulação -----

    def atualizar(self, dt):
        """Avança a partida por dt segundos, dividindo em passos de no máximo 1/60 s."""
        restante = dt
        while restante > 0 and self.estado == "jogando":
            passo = min(restante, PASSO_MAXIMO)   # passo pequeno garante colisões corretas
            self._passo(passo)
            restante -= passo

    def _passo(self, dt):
        """Executa um único passo da simulação."""
        self.tempo += dt
        self.rolagem += self.velocidade_rolagem() * dt          # o rio desce
        self.aviao.invulneravel = max(0.0, self.aviao.invulneravel - dt)
        self.aviao.mover(dt, LARGURA, ALTURA)                   # move o avião
        self.combustivel -= dt                                  # o combustível acaba aos poucos
        self._mover_objetos(dt)                                 # desce navios, pontes, postos...
        self._sortear(dt)                                       # cria novos inimigos
        self._ajustar_ao_rio()                                  # encaixa tudo no rio
        self._colisoes()                                        # tiros, batidas e reabastecimento
        if self.combustivel <= 0:                               # tanque vazio custa uma vida
            self._perder_vida(reabastecer=True)
        self._limpar()                                          # remove o que já saiu ou morreu
        if self.vidas <= 0:
            self.estado = "fim"

    def _mover_objetos(self, dt):
        """Faz os objetos do cenário descerem junto com o rio e move helicópteros e tiros."""
        deslocamento = self.velocidade_rolagem() * dt
        for objeto in self.navios + self.pontes + self.postos + self.helicopteros:
            objeto.y += deslocamento
        for heli in self.helicopteros:
            heli.mover_horizontal(dt, LARGURA)
        for tiro in self.tiros:
            tiro.mover(dt)

    def _sortear(self, dt):
        """Desconta o tempo de espera de cada tipo e cria objetos quando chega a vez."""
        fator = 1 + 0.2 * (self.nivel() - 1)   # mais inimigos conforme a dificuldade sobe
        intervalos = {                          # (mínimo, máximo) em segundos entre sorteios
            "navio": (0.8, 1.6),
            "helicoptero": (3.0, 5.0),
            "ponte": (10.0, 14.0),
            "posto": (6.0, 9.0),
        }
        for tipo in self.espera:
            self.espera[tipo] -= dt
            if self.espera[tipo] <= 0:
                self._criar(tipo)
                minimo, maximo = intervalos[tipo]
                divisor = fator if tipo in ("navio", "helicoptero") else 1.0
                self.espera[tipo] = self.rng.uniform(minimo, maximo) / divisor

    def _criar(self, tipo):
        """Cria um objeto novo logo acima da tela."""
        if tipo == "navio":
            navio = Navio(0, -40)
            navio.fracao = self.rng.random()    # posição aleatória dentro do rio
            self.navios.append(navio)
        elif tipo == "helicoptero":
            direcao = self.rng.choice([-1, 1])  # sorteia de que lado ele entra
            heli = Helicoptero(0, -40, direcao)
            if direcao < 0:                     # entrou pela direita: começa na borda direita
                heli.x = LARGURA - heli.largura
            self.helicopteros.append(heli)
        elif tipo == "ponte":
            self.pontes.append(Ponte(0, -30, LARGURA))
        elif tipo == "posto":
            self.postos.append(Posto(0, -30))

    def _ajustar_ao_rio(self):
        """Encaixa navios, pontes e postos nas margens atuais do rio."""
        for navio in self.navios:
            esquerda, direita = self.margens(navio.y)
            navio.x = esquerda + navio.fracao * (direita - esquerda - navio.largura)
        for posto in self.postos:
            esquerda, direita = self.margens(posto.y)
            posto.x = (esquerda + direita) / 2 - posto.largura / 2
        for ponte in self.pontes:
            esquerda, direita = self.margens(ponte.y)
            ponte.x = esquerda                  # a ponte vai de uma margem à outra
            ponte.largura = direita - esquerda

    def _colisoes(self):
        """Verifica tiros acertando inimigos, batidas do avião e reabastecimento."""
        aviao = self.aviao

        # 1) tiros acertando alvos
        for tiro in self.tiros:
            if not tiro.viva:
                continue
            for alvo in self.navios + self.helicopteros:
                if alvo.viva and tiro.colide_com(alvo):
                    alvo.viva = False            # o alvo é destruído
                    tiro.viva = False            # o tiro é consumido
                    self.pontos += alvo.pontos
                    break
            if not tiro.viva:
                continue
            for ponte in self.pontes:
                if ponte.viva and tiro.colide_com(ponte):
                    tiro.viva = False
                    ponte.vida -= 1              # cada tiro tira um pedaço da ponte
                    if ponte.vida <= 0:
                        ponte.viva = False
                        self.pontos += ponte.pontos
                    break

        # 2) batidas do avião (só quando não está invulnerável)
        if aviao.invulneravel <= 0:
            batida = False
            for alvo in self.navios + self.helicopteros:
                if alvo.viva and aviao.colide_com(alvo):
                    alvo.viva = False            # o inimigo também explode
                    batida = True
            for ponte in self.pontes:
                if ponte.viva and aviao.colide_com(ponte):
                    batida = True
            if self._fora_do_rio():              # encostou na margem
                batida = True
            if batida:
                self._perder_vida()

        # 3) reabastecimento: passar sobre um posto enche o tanque
        for posto in self.postos:
            if aviao.colide_com(posto):
                self.combustivel = COMBUSTIVEL_MAXIMO

    def _fora_do_rio(self):
        """True se o avião está (mesmo que parcialmente) sobre a margem."""
        esquerda, direita = self.margens(self.aviao.y)
        return self.aviao.x < esquerda or self.aviao.x + self.aviao.largura > direita

    def _perder_vida(self, reabastecer=False):
        """Tira uma vida, reposiciona o avião e, se pedido, enche o tanque."""
        self.vidas -= 1
        self.aviao.x = self.centro_rio(ALTURA - 100) - self.aviao.largura / 2  # volta ao centro do rio
        self.aviao.y = ALTURA - 100
        self.aviao.invulneravel = TEMPO_INVULNERAVEL   # um pequeno tempo de proteção
        if reabastecer:
            self.combustivel = COMBUSTIVEL_MAXIMO

    def _limpar(self):
        """Remove da lista os objetos mortos ou que já saíram da tela."""
        limite = ALTURA + 60
        self.navios = [n for n in self.navios if n.viva and n.y < limite]
        self.helicopteros = [h for h in self.helicopteros if h.viva and h.y < limite]
        self.pontes = [p for p in self.pontes if p.viva and p.y < limite]
        self.postos = [p for p in self.postos if p.y < limite]
        self.tiros = [t for t in self.tiros if t.viva]
