"""Testes da lógica do River Strike (rodam sem abrir janela)."""

from entidades import colidem, Navio, Posto, Tiro
from jogo import Jogo, COMBUSTIVEL_MAXIMO, VIDAS_INICIAIS


def test_colidem_detecta_sobreposicao_e_separacao():
    assert colidem((0, 0, 10, 10), (5, 5, 10, 10))       # se cruzam
    assert not colidem((0, 0, 10, 10), (10, 0, 5, 5))    # encostam mas não se sobrepõem


def test_tiro_destroi_navio_e_soma_30_pontos():
    j = Jogo(semente=1)
    navio = Navio(j.aviao.x, j.aviao.y - 40)             # navio logo acima do avião
    j.navios.append(navio)
    j.tiros.append(Tiro(navio.x + navio.largura / 2, navio.y + 8))  # tiro atinge o navio
    j._colisoes()
    assert j.pontos == 30
    assert not navio.viva


def test_tanque_vazio_custa_vida_e_reabastece():
    j = Jogo(semente=1)
    j.combustivel = 0.01
    j.atualizar(0.02)
    assert j.vidas == VIDAS_INICIAIS - 1
    # depois de reabastecer, sobra só o pequeno resto do passo que ainda não foi consumido
    assert j.combustivel > COMBUSTIVEL_MAXIMO - 0.1


def test_posto_reabastece_o_tanque():
    j = Jogo(semente=1)
    j.combustivel = 5
    j.postos.append(Posto(j.aviao.x, j.aviao.y))         # posto sob o avião
    j._colisoes()
    assert j.combustivel == COMBUSTIVEL_MAXIMO


def test_dificuldade_sobe_a_cada_1000_pontos():
    j = Jogo(semente=1)
    largura_inicial = j.largura_rio()
    velocidade_inicial = j.velocidade_rolagem()
    j.pontos = 1000
    assert j.nivel() == 2
    assert j.largura_rio() < largura_inicial             # rio mais estreito
    assert j.velocidade_rolagem() > velocidade_inicial   # cenário mais rápido


def test_passo_maximo_de_um_sessenta_avos(monkeypatch):
    j = Jogo(semente=1)
    passos = []
    monkeypatch.setattr(j, "_passo", lambda dt: passos.append(dt))  # registra cada passo
    j.atualizar(0.5)
    assert all(p <= 1 / 60 + 1e-9 for p in passos)
    assert abs(sum(passos) - 0.5) < 1e-9


def test_mesma_semente_gera_mesma_partida():
    def simular(semente):
        j = Jogo(semente=semente)
        for _ in range(600):                             # 10 segundos de jogo
            j.atualizar(1 / 60)
        return (j.pontos, j.vidas, len(j.navios), round(j.rolagem, 6))
    assert simular(7) == simular(7)


def test_fim_de_jogo_quando_acabam_as_vidas():
    j = Jogo(semente=1)
    j.vidas = 1
    j.combustivel = 0.001                                # vai acabar já no próximo passo
    j.atualizar(0.01)
    assert j.vidas == 0
    assert j.estado == "fim"
