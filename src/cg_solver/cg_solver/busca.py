from collections import deque

from .grade import Pos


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
