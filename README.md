# Ponderada Fabi

## Rodar

Terminal 1, o jogo: `ros2 run cg maze` (ou `--map 1.csv`, `--generate`).

Terminal 2:

- Navegação (`/get_map` + BFS): `ros2 run cg_solver navegador`
- Mapeamento (sensores + DFS, sem `/get_map`): `ros2 run cg_solver mapeador`


## Testes

```bash
cd src/cg_solver && python3 -m pytest test
```

## Como funciona

- **Navegação:** cada célula livre é um vértice e as vizinhas livres são arestas; a BFS dá o menor caminho até o alvo.
- **Mapeamento:** DFS com pilha explícita. O robô avança para uma célula livre não visitada e, sem saída, desempilha voltando um passo. A pose vem de odometria a partir de (0, 0); a posição devolvida pelo jogo só serve de conferência. O alvo é visto pelos sensores, mas o robô não entra nele (o jogo trava na vitória).
- **Prova do mapa:** ao final, compara com o `/get_map`, salva o CSV, reinicia o jogo e chega ao alvo usando só o mapa construído.

Código em `src/cg_solver/cg_solver/`: `busca.py` (BFS e DFS), `grade.py`, `navegador.py`, `mapeador.py`.

## Resultados

| Labirinto | Passos explorando | Acerto | Cobertura | Caminho até o alvo |
|--|--|--|--|--|
| `test.csv` | 1454 | 100% | 100% | 25 |
| `1.csv` | 780 | 100% | 100% | 102 |
| gerado (`--generate`) | 780 | 100% | 100% | 84 |

## Limitações

Uma área que só pode ser alcançada passando pelo alvo não é explorada.
