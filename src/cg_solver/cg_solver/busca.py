from collections import deque
from typing import Protocol

from .grade import DIRECOES, VIZINHOS_SENSOR, Pos, caminho_para_direcoes, somar

ORDEM_DFS = ('up', 'right', 'down', 'left')


def bfs(inicio: Pos, objetivo: Pos, vizinhos) -> list[Pos] | None:
    fila = deque([inicio])
    visitados = {inicio}
    pai: dict[Pos, Pos] = {}

    while fila:
        atual = fila.popleft()
        if atual == objetivo:
            caminho = [atual]
            while caminho[-1] != inicio:
                caminho.append(pai[caminho[-1]])
            return caminho[::-1]
        for vizinho in vizinhos(atual):
            if vizinho not in visitados:
                visitados.add(vizinho)
                pai[vizinho] = atual
                fila.append(vizinho)

    return None


class Robo(Protocol):
    def sentir(self) -> dict[str, str]: ...

    def mover(self, direcao: str) -> bool: ...


def registrar_leitura(mapa: dict[Pos, str], pose: Pos, leitura: dict[str, str]) -> None:
    for nome, delta in VIZINHOS_SENSOR.items():
        if nome in leitura:
            mapa.setdefault(somar(pose, delta), leitura[nome])


def explorar_dfs(robo: Robo) -> dict[Pos, str]:
    pose = (0, 0)
    mapa = {pose: 'f'}
    registrar_leitura(mapa, pose, robo.sentir())
    visitados = {pose}
    pilha = [pose]

    while pilha:
        proxima = None
        for direcao in ORDEM_DFS:
            vizinho = somar(pose, DIRECOES[direcao])
            if mapa.get(vizinho) == 'f' and vizinho not in visitados:
                proxima = direcao
                break

        if proxima is not None:
            destino = somar(pose, DIRECOES[proxima])
            if robo.mover(proxima):
                pose = destino
                visitados.add(pose)
                pilha.append(pose)
                registrar_leitura(mapa, pose, robo.sentir())
            else:
                mapa[destino] = 'b'
        else:
            pilha.pop()
            if pilha:
                destino = pilha[-1]
                volta = caminho_para_direcoes([pose, destino])[0]
                if not robo.mover(volta):
                    raise RuntimeError(
                        f'falha ao voltar de {pose} para {destino}')
                pose = destino

    return mapa
