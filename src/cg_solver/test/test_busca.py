from pathlib import Path

import pytest

from cg_solver.busca import bfs
from cg_solver.grade import encontrar, ler_csv, vizinhos_na_grade


def grade(*linhas):
    return [list(linha) for linha in linhas]


GRADE_PEQUENA = grade('bbbbb', 'brffb', 'bbbfb', 'btffb', 'bbbbb')
GRADE_SEM_SAIDA = grade('bbbbb', 'brbtb', 'bbbbb')
PASTA_MAPAS = Path(__file__).resolve().parents[2] / 'culling_games' / 'src' / 'cg' / 'maps'
MAPAS_DO_JOGO = sorted(PASTA_MAPAS.glob('*.csv')) if PASTA_MAPAS.is_dir() else []


def test_bfs_menor_caminho_grade_pequena():
    assert bfs((1, 1), (3, 1), vizinhos_na_grade(GRADE_PEQUENA)) == [
        (1, 1), (1, 2), (1, 3), (2, 3), (3, 3), (3, 2), (3, 1)]


def test_bfs_sem_caminho_devolve_none():
    assert bfs((1, 1), (1, 3), vizinhos_na_grade(GRADE_SEM_SAIDA)) is None


def test_bfs_inicio_igual_objetivo():
    assert bfs((1, 1), (1, 1), vizinhos_na_grade(GRADE_PEQUENA)) == [(1, 1)]


def test_bfs_mapa_aberto_tem_25_passos():
    if not (PASTA_MAPAS / 'test.csv').exists():
        pytest.skip('jogo não clonado em src/culling_games')
    g = ler_csv(PASTA_MAPAS / 'test.csv')
    assert len(bfs(encontrar(g, 'r'), encontrar(g, 't'), vizinhos_na_grade(g))) - 1 == 25


@pytest.mark.parametrize('arquivo', MAPAS_DO_JOGO, ids=lambda p: p.name)
def test_bfs_caminho_valido_em_todos_os_mapas(arquivo):
    g = ler_csv(arquivo)
    inicio, alvo = encontrar(g, 'r'), encontrar(g, 't')
    caminho = bfs(inicio, alvo, vizinhos_na_grade(g))
    assert caminho[0] == inicio and caminho[-1] == alvo
    for (l1, c1), (l2, c2) in zip(caminho, caminho[1:]):
        assert abs(l1 - l2) + abs(c1 - c2) == 1
        assert g[l2][c2] != 'b'
