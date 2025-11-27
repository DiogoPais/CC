import threading

from mission_link import MissionLinkProtocol
from mensagem import Mensagem
from missons import *
from estado_rovers import EstadoRover
from telemetry_client import run_telemetria_loop
import exec_missions
import time

rover_id = "R-12"
ip = "10.0.1.10"
porta = 8888
tcp = 9000

def main():
    rover = EstadoRover(rover_id, 1, 1)
    ml = MissionLinkProtocol(ip, porta)

    t_tcp = threading.Thread(target=run_telemetria_loop, args=(rover, ip, tcp))
    t_tcp.daemon = True
    t_tcp.start()

    while True:
        if rover.estado == "idle":
            pedido = Mensagem(3, rover_id, 0, time.strftime("%d/%m/%Y %H:%M:%S"), None)
            ml.send(pedido)

        msg_recebido, addr = ml.listen_packet()
        if msg_recebido.tipo == 0:
            missao = msg_recebido.payload
            rover.estado = missao.misson_id
            if isinstance(missao, ColetaAmostras):
                exec_missions.exec_coleta(missao, rover, ml)

if __name__ == "__main__":
    main()