import argparse
import sys
import time

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.qos import qos_profile_sensor_data
from rclpy.utilities import remove_ros_args

from cg_interfaces.msg import RobotSensors
from cg_interfaces.srv import Reset

from .busca import bfs, explorar_dfs
from .grade import (DIRECOES, VIZINHOS_SENSOR, caminho_para_direcoes, comparar_com_gabarito,
                    encontrar, mapa_para_grade, salvar_csv, somar, vizinhos_no_mapa)
from .navegador import Navegador, posicao


class Mapeador(Navegador):
    def __init__(self):
        super().__init__('mapeador')
        self.cli_reset = self.create_client(Reset, 'reset')
        self.ultima_leitura = None
        self.contador = 0
        self.create_subscription(RobotSensors, '/culling_games/robot_sensors',
                                 self.ao_receber_sensores, qos_profile_sensor_data)

    def ao_receber_sensores(self, msg):
        self.ultima_leitura = {nome: getattr(msg, nome) for nome in VIZINHOS_SENSOR}
        self.contador += 1

    def esperar_leitura_nova(self, quantidade=3):
        alvo = self.contador + quantidade
        while self.contador < alvo:
            rclpy.spin_once(self, timeout_sec=0.1)

    def reiniciar(self):
        self.chamar(self.cli_reset, Reset.Request(is_random=False, map_name=''))
        fim = time.monotonic() + 1.0
        while time.monotonic() < fim:
            rclpy.spin_once(self, timeout_sec=0.05)
        self.esperar_leitura_nova()


class RoboROS:
    def __init__(self, no, atraso):
        self.no = no
        self.atraso = atraso
        self.pose = (0, 0)
        self.origem_abs = None
        self.passos = 0

    def sentir(self):
        return dict(self.no.ultima_leitura)

    def mover(self, direcao):
        resp = self.no.mover(direcao)
        time.sleep(self.atraso)
        self.no.esperar_leitura_nova()
        if not resp.success:
            return False

        self.passos += 1
        self.pose = somar(self.pose, DIRECOES[direcao])
        real = posicao(resp.robot_pos)
        if self.origem_abs is None:
            self.origem_abs = (real[0] - self.pose[0], real[1] - self.pose[1])
        elif somar(self.origem_abs, self.pose) != real:
            self.no.get_logger().warn(
                f'odometria divergiu')
        return True


def mapear(no, atraso, saida):
    for cliente in (no.cli_mover, no.cli_mapa, no.cli_reset):
        cliente.wait_for_service()
    no.reiniciar()

    robo = RoboROS(no, atraso)
    mapa = explorar_dfs(robo)
    no.get_logger().info(f'Exploração concluída')

    grade_real = no.obter_grade()
    acerto, cobertura = comparar_com_gabarito(mapa, grade_real, encontrar(grade_real, 'r'))
    no.get_logger().info(f'Conferência com /get_map: acerto {acerto:.1f}%, cobertura {cobertura:.1f}%')

    salvar_csv(saida, mapa_para_grade(mapa)[0])
    no.get_logger().info(f'Mapa salvo em {saida}')

    alvo = next((pos for pos, valor in mapa.items() if valor == 't'), None)
    if alvo is None:
        no.get_logger().warn('alvo não encontrado ')
        return 0

    no.reiniciar()
    caminho = bfs((0, 0), alvo, vizinhos_no_mapa(mapa))
    if caminho is None:
        no.get_logger().error('Não existe caminho até o alvo no mapa')
        return 1
    direcoes = caminho_para_direcoes(caminho)
    no.get_logger().info(f'Navegando no mapa construído: {len(direcoes)} passos')
    resp = no.executar(direcoes, atraso)
    if resp is not None and posicao(resp.robot_pos) == posicao(resp.target_pos):
        no.get_logger().info('Alvo alcançado usando só o mapa')
        return 0
    return 1


def main(args=None):
    parser = argparse.ArgumentParser(description='Mapeia o labirinto com sensores + DFS')
    parser.add_argument('--atraso', type=float, default=0.05, help='pausa entre passos')
    parser.add_argument('--saida', default='mapa_construido.csv', help='arquivo do mapa')
    opcoes = parser.parse_args(remove_ros_args(sys.argv)[1:])

    rclpy.init(args=args)
    no = Mapeador()
    codigo = 0
    try:
        codigo = mapear(no, opcoes.atraso, opcoes.saida)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    except Exception:
        if rclpy.ok():
            raise
    finally:
        no.destroy_node()
        rclpy.try_shutdown()
    sys.exit(codigo)
