"""Testes do placar: leitura tolerante, top 5 e gravação em JSON."""

import placar


def test_arquivo_ausente_devolve_lista_vazia(tmp_path):
    assert placar.carregar(str(tmp_path / "nao_existe.json")) == []


def test_arquivo_corrompido_nao_quebra(tmp_path):
    caminho = tmp_path / "placar.json"
    caminho.write_text("{isso não é json", encoding="utf-8")
    assert placar.carregar(str(caminho)) == []


def test_guarda_somente_as_5_melhores():
    lista = []
    for i, pontos in enumerate([100, 500, 300, 50, 700, 20, 900]):
        lista = placar.inserir(lista, f"J{i}", pontos)
    assert len(lista) == 5
    assert [r["pontos"] for r in lista] == [900, 700, 500, 300, 100]


def test_salvar_e_carregar_ida_e_volta(tmp_path):
    caminho = str(tmp_path / "placar.json")
    lista = placar.inserir([], "Ana", 250)
    assert placar.salvar(lista, caminho)
    assert placar.carregar(caminho) == lista


def test_qualifica_so_quando_supera_a_ultima_vaga():
    cheia = [{"nome": f"J{i}", "pontos": 100 * (i + 1)} for i in range(5)]  # 100..500
    assert placar.qualifica(cheia, 600)
    assert not placar.qualifica(cheia, 50)
    assert placar.qualifica([], 0)
