import socket
import time
import random

from mensagem import Mensagem
from update import UpdateAmostras, UpdateImagens, UpdateAmbiental
from final import FinalAmostras, FinalImagens, FinalAmbiental
from mission_ser import serialize_message, deserialize_message

ROVER_ID = "R-01"
SERVER_IP = "10.0.1.10" 
SERVER_PORT = 8000          

TIPO_MISSAO = 0
TIPO_UPDATE = 1
TIPO_FINAL = 2
TIPO_REQUEST = 3
TIPO_ACK = 4


def enviar_e_esperar_ack(sock, msg, addr, timeout=2.0, tentativas=3):
    """
    Envia uma mensagem e espera um ACK com o mesmo seq.
    Em caso de timeout, retransmite até 'tentativas'.
    """
    buf = serialize_message(msg)

    for tentativa in range(tentativas):
        sock.sendto(buf, addr)
        print(f"[ROVER] Enviado (tentativa {tentativa+1}): tipo={msg.tipo} seq={msg.seq}")

        sock.settimeout(timeout)
        try:
            data, _ = sock.recvfrom(4096)
            resposta = deserialize_message(data)

            if resposta.tipo == TIPO_ACK and resposta.seq == msg.seq:
                print("[ROVER] ACK recebido!")
                return True

        except socket.timeout:
            print("[Rover] Timeout à espera de ACK...")

    print("[ROVER] Falha ao obter ACK após várias tentativas!")
    return False


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    addr = (SERVER_IP, SERVER_PORT)

    print(f"[ROVER] MissionLink ativo. A contactar Nave-Mãe {SERVER_IP}:{SERVER_PORT}...")

    seq = 0
    ts = time.strftime("%d/%m/%Y-%H:%M", time.localtime())

    pedido = Mensagem(
        tipo=TIPO_REQUEST,
        rover_id=ROVER_ID,
        seq=seq,
        timestamp=ts,
        payload=None
    )

    enviar_e_esperar_ack(sock, pedido, addr)

    print("[ROVER] Pedido de missão enviado. À espera da missão...")

    while True:
        data, _ = sock.recvfrom(4096)
        msg = deserialize_message(data)

        if msg.tipo == TIPO_MISSAO:
            missão = msg.payload
            print(f"\n[ROVER] Missão recebida: {missão.misson_id}")
            missão.display()
            break

    ack = Mensagem(
        tipo=TIPO_ACK,
        rover_id=ROVER_ID,
        seq=msg.seq,
        timestamp=ts,
        payload=None
    )
    sock.sendto(serialize_message(ack), addr)

    print("\n[ROVER] A executar missão...\n")

    update_interval = missão.update_interval
    coord_x, coord_y = missão.coordenadas

    for i in range(5):  #por exemplo 5 updates
        time.sleep(update_interval / 10)

        dx = random.randint(-3, 3)
        dy = random.randint(-3, 3)
        x = coord_x + dx
        y = coord_y + dy

        if missão.tipo == 0:  # ColetaAmostras
            payload = UpdateAmostras(missão.misson_id, i+1, (x, y))

        elif missão.tipo == 1:  # CapturaImagens
            payload = UpdateImagens(missão.misson_id, i+1, (x, y))

        elif missão.tipo == 2:  # AnaliseAmbiental
            temp = random.randint(-20, 40)
            press = random.randint(900, 1100)
            umi = random.randint(10, 90)
            payload = UpdateAmbiental(missão.misson_id, temp, press, umi, (x, y))

        seq += 1
        ts = time.strftime("%d/%m/%Y-%H:%M", time.localtime())

        update_msg = Mensagem(
            tipo=TIPO_UPDATE,
            rover_id=ROVER_ID,
            seq=seq,
            timestamp=ts,
            payload=payload
        )

        enviar_e_esperar_ack(sock, update_msg, addr)

    print("\n[ROVER] Missão concluída! A enviar FINAL...")

    seq += 1
    ts = time.strftime("%d/%m/%Y-%H:%M", time.localtime())

    if missão.tipo == 0:
        final_payload = FinalAmostras(missão.misson_id, 5)

    elif missão.tipo == 1:
        final_payload = FinalImagens(missão.misson_id, [])

    else:
        final_payload = FinalAmbiental(missão.misson_id, [], [], [])

    final_msg = Mensagem(
        tipo=TIPO_FINAL,
        rover_id=ROVER_ID,
        seq=seq,
        timestamp=ts,
        payload=final_payload
    )
    enviar_e_esperar_ack(sock, final_msg, addr)
    print("[ROVER] FINAL enviado. Missão terminada com sucesso.")

if __name__ == "__main__":
    main()