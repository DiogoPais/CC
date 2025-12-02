import threading
import time
from mission_link import MissionLinkProtocol
from missons import ColetaAmostras
from missons import CapturaImagens
from missons import AnaliseAmbiental
from mensagem import Mensagem
from telemetry_server import start_telemetry_server

IP_NAVE = "0.0.0.0"
PORTA_UDP = 8888
PORTA_TCP = 9000


def main():
    t_tcp = threading.Thread(target=start_telemetry_server, args=(IP_NAVE, PORTA_TCP))
    t_tcp.daemon = True
    t_tcp.start()

    ml = MissionLinkProtocol(IP_NAVE, PORTA_UDP, role='server')
    print(f"[NAVE] Sistema de Missão (UDP) a ouvir na porta {PORTA_UDP}...")

    while True:
        try:
            msg, addr = ml.listen_packet()

            if msg:
                rover_id = msg.rover_id

                if msg.tipo == 3:
                    print(f"[NAVE] Pedido de missão recebido de {rover_id} em {addr}")

                    missao = AnaliseAmbiental(
                        mission_id="M-01",
                        coordenadas=(10, 20),
                        tempo_limite=30,
                        update_interval=2,
                    )

                    resposta = Mensagem(0, rover_id, msg.seq + 1, time.strftime("%d/%m/%Y-%H:%M:%S"), missao)

                    ml.send(resposta, addr)
                    print(f"[NAVE] Missão M-01 enviada para {rover_id}")

                elif msg.tipo == 1:
                    if isinstance(missao, ColetaAmostras):
                        print(f"[NAVE] Update da Missão de {rover_id}: {msg.payload.nr_amostras} amostras")
                    elif isinstance(missao, CapturaImagens):
                        print(f"[NAVE] Update da Missão de {rover_id}: {msg.payload.nr_fotos} fotos")
                    else:
                        print(f"[NAVE] Update da Missão de {rover_id}: {msg.payload.temperatura} C, {msg.payload.pressao} hPa, {msg.payload.umidade} %")

                elif msg.tipo == 2:
                    if isinstance(missao, ColetaAmostras):
                        print(f"[NAVE] CONCLUSÃO: {rover_id} terminou a missão com sucesso!")
                    elif isinstance(missao, CapturaImagens):
                        print(f"[NAVE] CONCLUSÃO: {rover_id} terminou a missão com sucesso!")
                        print(msg.payload.imagens)
                    else:
                        print(f"[NAVE] CONCLUSÃO: {rover_id} terminou a missão com sucesso!")
                        print(f"Temperaturas: {msg.payload.lista_temperatura}")
                        print(f"Pressao: {msg.payload.lista_pressao}")
                        print(f"Humidade: {msg.payload.lista_umidade}")


        except KeyboardInterrupt:
            print("\nA desligar Nave...")
            ml.close()
            break
        except Exception as e:
            print(f"[NAVE] Erro no loop principal: {e}")


if __name__ == "__main__":
    main()