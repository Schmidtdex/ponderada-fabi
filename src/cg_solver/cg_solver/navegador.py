import argparse
import sys
import time

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.utilities import remove_ros_args

from cg_interfaces.srv import GetMap, MoveCmd

from .busca import bfs
from .grade import caminho_para_direcoes, desachatar, encontrar, vizinhos_na_grade


def posicao(arr):
    return tuple(int(v) for v in arr)


class Navegador(Node):
    def __init__(self, nome='navegador'):
        super().__init__(nome)
        self.cli_mover = self.create_client(MoveCmd, 'move_command')
        self.cli_mapa = self.create_client(GetMap, 'get_map')


    def chamar(self, cliente, requisicao):
        futuro = cliente.call_async(requisicao)
        rclpy.spin_until_future_complete(self, futuro)
        return futuro.result()

    def obter_grade(self):
        resp = self.chamar(self.cli_mapa, GetMap.Request())
        forma = tuple(int(v) for v in resp.occupancy_grid_shape)
        return desachatar(list(resp.occupancy_grid_flattened), forma)

    def mover(self, direcao):
        return self.chamar(self.cli_mover, MoveCmd.Request(direction=direcao))

    def executar(self, direcoes, atraso):
        resp = None
        for direcao in direcoes:
            resp = self.mover(direcao)
            if not resp.success:
                self.get_logger().error(
                    f"movimento '{direcao}' falhou ")
                return resp
            time.sleep(atraso)
        return resp


def navegar(no, atraso):
    no.esperar_servico(no.cli_mover, '/move_command')
    no.esperar_servico(no.cli_mapa, '/get_map')

    grade = no.obter_grade()
    inicio, alvo = encontrar(grade, 'r'), encontrar(grade, 't')
    if alvo is None:
        no.get_logger().error('Alvo não encontrado')
        return 1

    caminho = bfs(inicio, alvo, vizinhos_na_grade(grade))
    if caminho is None:
        no.get_logger().error('Não existe caminho até o alvo')
        return 1

    direcoes = caminho_para_direcoes(caminho)
    no.get_logger().info(f'Caminho encontrado com {len(direcoes)} passos')
    resp = no.executar(direcoes, atraso)
    if resp is not None and posicao(resp.robot_pos) == posicao(resp.target_pos):
        no.get_logger().info('Alvo alcançado!')
        return 0
    return 1


def main(args=None):
    parser = argparse.ArgumentParser(description='Navega até o alvo usando BFS')
    parser.add_argument('--atraso', type=float, default=0.1,
                        help='pausa entre passos')
    opcoes = parser.parse_args(remove_ros_args(sys.argv)[1:])

    rclpy.init(args=args)
    no = Navegador()
    codigo = 0
    try:
        codigo = navegar(no, opcoes.atraso)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    except Exception:
        if rclpy.ok():
            raise
    finally:
        no.destroy_node()
        rclpy.try_shutdown()
    sys.exit(codigo)
