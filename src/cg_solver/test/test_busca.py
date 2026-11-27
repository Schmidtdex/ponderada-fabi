from pathlib import Path

import pytest

from cg_solver.busca import bfs, explorar_dfs
from cg_solver.grade import DIRECOES, VIZINHOS_SENSOR, encontrar, ler_csv, somar, vizinhos_na_grade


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
        pytest.skip('jogo não clonado na pasta correta')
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


GRADE_DFS = grade('bbbbbbb', 'brffbfb', 'bfbfffb', 'bfbbbtb', 'bbbbbbb')
GRADE_ALVO_NO_MEIO = grade('bbbbbb', 'brftfb', 'bbbbbb')
GRADE_COM_MENTIRA = grade('bbbbb', 'brbfb', 'bfffb', 'bbbbb')


class RoboSimulado:
    def __init__(self, g):
        self.grade = [linha[:] for linha in g]
        self.pos = self.inicio = encontrar(self.grade, 'r')
        self.grade[self.pos[0]][self.pos[1]] = 'f'
        self.visitadas = {self.pos}
        self.pisou_no_alvo = False

    def sentir(self):
        leitura = {}
        for nome, delta in VIZINHOS_SENSOR.items():
            l, c = somar(self.pos, delta)
            leitura[nome] = self.grade[l][c]
        return leitura

    def mover(self, direcao):
        l, c = somar(self.pos, DIRECOES[direcao])
        if self.grade[l][c] == 'b':
            return False
        self.pos = (l, c)
        self.visitadas.add(self.pos)
        self.pisou_no_alvo |= self.grade[l][c] == 't'
        return True


class RoboMentiroso(RoboSimulado):
    def __init__(self, g):
        super().__init__(g)
        self.mentiu = False

    def sentir(self):
        leitura = super().sentir()
        if not self.mentiu:
            leitura['right'] = 'f'
            self.mentiu = True
        return leitura


class RoboQueTravaNaVolta(RoboSimulado):
    def mover(self, direcao):
        if len(self.visitadas) > 1:
            return False
        return super().mover(direcao)


def alcancaveis_sem_alvo(g, inicio):
    vistos, pilha = {inicio}, [inicio]
    while pilha:
        p = pilha.pop()
        for delta in DIRECOES.values():
            l, c = somar(p, delta)
            if g[l][c] in ('f', 'r') and (l, c) not in vistos:
                vistos.add((l, c))
                pilha.append((l, c))
    return vistos


def confere_mapa(mapa, g, inicio):
    for (l, c), valor in mapa.items():
        real = g[inicio[0] + l][inicio[1] + c]
        assert valor == ('f' if real == 'r' else real), (l, c)


GRADES_DFS = [GRADE_DFS, GRADE_ALVO_NO_MEIO] + [ler_csv(a) for a in MAPAS_DO_JOGO]


@pytest.mark.parametrize('g', GRADES_DFS)
def test_dfs_mapa_correto_visita_tudo_sem_pisar_no_alvo_e_volta(g):
    robo = RoboSimulado(g)
    mapa = explorar_dfs(robo)
    confere_mapa(mapa, g, robo.inicio)
    assert not robo.pisou_no_alvo
    assert robo.visitadas == alcancaveis_sem_alvo(g, robo.inicio)
    assert robo.pos == robo.inicio


def test_dfs_nao_explora_alem_do_alvo():
    robo = RoboSimulado(GRADE_ALVO_NO_MEIO)
    mapa = explorar_dfs(robo)
    assert robo.visitadas == {(1, 1), (1, 2)}
    assert mapa[(0, 2)] == 't'
    assert (0, 3) not in mapa


def test_dfs_marca_parede_quando_movimento_falha():
    robo = RoboMentiroso(GRADE_COM_MENTIRA)
    mapa = explorar_dfs(robo)
    assert mapa[(0, 1)] == 'b'
    assert robo.visitadas == alcancaveis_sem_alvo(GRADE_COM_MENTIRA, robo.inicio)


def test_dfs_erro_se_movimento_de_volta_falhar():
    with pytest.raises(RuntimeError):
        explorar_dfs(RoboQueTravaNaVolta(GRADE_DFS))
