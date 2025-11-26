from mission_link import MissionLinkProtocol
from mensagem import Mensagem
from missons import *
import time

rover_id = "R-12"
ip = "10.0.1.10"
porta = 8888

ml = MissionLinkProtocol(ip, porta)

mensagem = Mensagem(3, rover_id, 0, time.strftime("%d/%m/%Y %H:%M:%S"), None)
mensagem.display()

ml.send(mensagem)

msg_recebido, addr = ml.listen_packet()
if msg_recebido:
    msg_recebido.display()