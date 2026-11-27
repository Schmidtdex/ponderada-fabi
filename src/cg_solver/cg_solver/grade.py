import csv

Pos = tuple[int, int]

DIRECOES: dict[str, Pos] = {'up': (-1, 0), 'down': (1, 0), 'left': (0, -1), 'right': (0, 1)}
OPOSTA = {'up': 'down', 'down': 'up', 'left': 'right', 'right': 'left'}
VIZINHOS_SENSOR: dict[str, Pos] = {
    **DIRECOES,
    'up_left': (-1, -1), 'up_right': (-1, 1),
    'down_left': (1, -1), 'down_right': (1, 1),
}


def somar(pos: Pos, delta: Pos) -> Pos:
    return pos[0] + delta[0], pos[1] + delta[1]


def desachatar(lista: list[str], forma: tuple[int, int]) -> list[list[str]]:
    linhas, colunas = forma
    return [list(lista[i * colunas:(i + 1) * colunas]) for i in range(linhas)]


def encontrar(grade: list[list[str]], valor: str) -> Pos | None:
    for i, linha in enumerate(grade):
        for j, celula in enumerate(linha):
            if celula == valor:
                return i, j
    return None


def vizinhos_na_grade(grade: list[list[str]]):
    def vizinhos(pos: Pos) -> list[Pos]:
        resultado = []
        for delta in DIRECOES.values():
            l, c = somar(pos, delta)
            if 0 <= l < len(grade) and 0 <= c < len(grade[l]) and grade[l][c] != 'b':
                resultado.append((l, c))
        return resultado
    return vizinhos


def caminho_para_direcoes(caminho: list[Pos]) -> list[str]:
    nome_por_delta = {delta: nome for nome, delta in DIRECOES.items()}
    direcoes = []
    for atual, proximo in zip(caminho, caminho[1:]):
        delta = (proximo[0] - atual[0], proximo[1] - atual[1])
        if delta not in nome_por_delta:
            raise ValueError(f'{atual} e {proximo} não são vizinhos')
        direcoes.append(nome_por_delta[delta])
    return direcoes


def ler_csv(arquivo) -> list[list[str]]:
    with open(arquivo, newline='') as f:
        return [linha for linha in csv.reader(f) if linha]


def salvar_csv(arquivo, grade: list[list[str]]) -> None:
    with open(arquivo, 'w', newline='') as f:
        csv.writer(f, lineterminator='\n').writerows(grade)


def vizinhos_no_mapa(mapa: dict[Pos, str]):
    def vizinhos(pos: Pos) -> list[Pos]:
        return [v for v in (somar(pos, d) for d in DIRECOES.values()) if mapa.get(v) in ('f', 't')]
    return vizinhos


def mapa_para_grade(mapa: dict[Pos, str]) -> tuple[list[list[str]], Pos]:
    linhas = [l for l, _ in mapa]
    colunas = [c for _, c in mapa]
    l0, c0 = min(linhas), min(colunas)
    grade = [['b'] * (max(colunas) - c0 + 1) for _ in range(max(linhas) - l0 + 1)]
    for (l, c), valor in mapa.items():
        grade[l - l0][c - c0] = valor
    origem = (-l0, -c0)
    grade[origem[0]][origem[1]] = 'r'
    return grade, origem


def comparar_com_gabarito(mapa: dict[Pos, str], grade_real: list[list[str]],
                          deslocamento: Pos) -> tuple[float, float]:
    acertos = dentro = 0
    for pos, valor in mapa.items():
        l, c = somar(pos, deslocamento)
        if 0 <= l < len(grade_real) and 0 <= c < len(grade_real[l]):
            dentro += 1
            real = 'f' if grade_real[l][c] == 'r' else grade_real[l][c]
            acertos += valor == real
    total = sum(len(linha) for linha in grade_real)
    return 100 * acertos / len(mapa), 100 * dentro / total
