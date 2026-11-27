import pytest

from cg_solver.grade import (caminho_para_direcoes, comparar_com_gabarito, desachatar, encontrar,
                             mapa_para_grade, vizinhos_na_grade, vizinhos_no_mapa)

MAPA = {(0, 0): 'f', (0, 1): 'f', (0, 2): 't', (-1, 0): 'b'}


def test_desachatar():
    assert desachatar(['b', 'f', 'r', 't', 'f', 'b'], (2, 3)) == [['b', 'f', 'r'], ['t', 'f', 'b']]


def test_encontrar():
    g = [['b', 'r'], ['t', 'f']]
    assert encontrar(g, 'r') == (0, 1)
    assert encontrar(g, 't') == (1, 0)
    assert encontrar(g, 'x') is None


def test_caminho_para_direcoes():
    assert caminho_para_direcoes([(1, 1), (1, 2), (2, 2), (2, 1), (1, 1)]) == ['right', 'down', 'left', 'up']
    assert caminho_para_direcoes([(1, 1)]) == []


def test_caminho_nao_adjacente_da_erro():
    with pytest.raises(ValueError):
        caminho_para_direcoes([(1, 1), (3, 1)])


def test_vizinhos_na_grade_ignora_paredes_e_bordas():
    g = [['r', 'f'], ['b', 't']]
    assert sorted(vizinhos_na_grade(g)((0, 0))) == [(0, 1)]
    assert sorted(vizinhos_na_grade(g)((0, 1))) == [(0, 0), (1, 1)]


def test_mapa_para_grade():
    assert mapa_para_grade(MAPA) == ([['b', 'b', 'b'], ['r', 'f', 't']], (1, 0))


def test_comparar_com_gabarito():
    real = [['b', 'b', 'b'], ['r', 'f', 't']]
    assert comparar_com_gabarito(MAPA, real, (1, 0)) == (100.0, pytest.approx(66.67, abs=0.01))
    assert comparar_com_gabarito({**MAPA, (0, 1): 'b'}, real, (1, 0))[0] == 75.0
    assert comparar_com_gabarito({**MAPA, (0, 5): 'f'}, real, (1, 0))[0] == 80.0


def test_vizinhos_no_mapa():
    assert sorted(vizinhos_no_mapa(MAPA)((0, 1))) == [(0, 0), (0, 2)]
    assert vizinhos_no_mapa(MAPA)((5, 5)) == []
