import pytest

from cg_solver.grade import caminho_para_direcoes, desachatar, encontrar, vizinhos_na_grade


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
