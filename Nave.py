from mission_link import MissionLinkProtocol
from missons import *
from mensagem import Mensagem
import time

ml = MissionLinkProtocol("0.0.0.0", 8888, role='server')

while True:
    msg, addr = ml.listen_packet()
    msg.display()

    if msg:
        rover_id = msg.rover_id

        if msg.tipo == 3:
            missao = ColetaAmostras("M-01", (1,2), 2500, 500, "Pedras")
            mensagem = Mensagem(0, rover_id, msg.seq + 1, time.strftime("%d/%m/%Y-%H:%M:%S"), missao)
            mensagem.display()
            print(addr)
            ml.send(mensagem, addr)
