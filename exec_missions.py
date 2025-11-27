import time
import random
from missons import *
from update import *
from final import *
from mission_ser import *
from mensagem import Mensagem

def exec_coleta(missao, rover, ml):
    inicio = time.time()
    ultimo_update = inicio

    seq = 1
    amostras = 0
    chegou = False
    dest_x, dest_y = missao.coordenadas

    while (time.time() - inicio) < missao.tempo_limite:
        tick = 0.5
        time.sleep(tick)

        if not chegou:
            chegou = rover.mover(dest_x, dest_y, tick)
        else:
            rover.update(rover.x, rover.y, 0, 0.1, 0.05)
            if random.random() < 0.35: amostras+=1

        if (time.time() - ultimo_update) >= missao.update_interval:
            up = UpdateAmostras(missao.misson_id, amostras, (rover.x, rover.y))
            msg = Mensagem(1, rover.id, seq, time.strftime("%d/%m/%Y %H:%M:%S"), up)

            ml.send(msg)
            ultimo_update = time.time()
            seq+=1

    final = FinalAmostras(missao.misson_id, amostras)
    msg_final = Mensagem(2, rover.id, seq, time.strftime("%d/%m/%Y %H:%M:%S"), final)
    ml.send(msg_final)
    chegou_posto = False
    while not chegou_posto:
        chegou_posto = rover.mover(0,0, 0.5)
        if chegou_posto:
            rover.carregar()
