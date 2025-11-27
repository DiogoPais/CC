import threading
import time
from mission_link import MissionLinkProtocol
from missons import ColetaAmostras
from mensagem import Mensagem
# Importar a função de iniciar o servidor
from telemetry_server import start_telemetry_server

# --- CONFIGURAÇÕES ---
IP_NAVE = "0.0.0.0"
PORTA_UDP = 8888
PORTA_TCP = 9000  # Deve bater certo com a variável 'tcp' no rover.py


def main():
    # 1. Iniciar o Servidor de Telemetria (TCP) em background
    # O daemon=True garante que se a Nave fechar, o servidor TCP fecha também
    t_tcp = threading.Thread(target=start_telemetry_server, args=(IP_NAVE, PORTA_TCP))
    t_tcp.daemon = True
    t_tcp.start()

    # 2. Iniciar o Protocolo de Missão (UDP)
    ml = MissionLinkProtocol(IP_NAVE, PORTA_UDP, role='server')
    print(f"[NAVE] Sistema de Missão (UDP) a ouvir na porta {PORTA_UDP}...")

    # 3. Loop Principal (Gerir Missões)
    while True:
        try:
            # Fica à espera de pacotes UDP
            msg, addr = ml.listen_packet()

            if msg:
                # msg.display() # Opcional: ver detalhe de tudo o que chega
                rover_id = msg.rover_id

                # TIPO 3: Rover a pedir missão (Request)
                if msg.tipo == 3:
                    print(f"[NAVE] Pedido de missão recebido de {rover_id} em {addr}")

                    # Criar uma missão de teste
                    missao = ColetaAmostras(
                        mission_id="M-01",
                        coordenadas=(10, 20),  # Coordenadas alvo
                        tempo_limite=30,  # 15 segundos
                        update_interval=2,  # Updates a cada 2s
                        tipo_amostra="Rochas"
                    )

                    # Tipo 0 = Nova Missão (Segundo o teu mission_ser.py)
                    resposta = Mensagem(0, rover_id, msg.seq + 1, time.strftime("%d/%m/%Y-%H:%M:%S"), missao)

                    ml.send(resposta, addr)
                    print(f"[NAVE] Missão M-01 enviada para {rover_id}")

                # TIPO 1: Rover a mandar Update de Missão
                elif msg.tipo == 1:
                    print(f"[NAVE] Update da Missão de {rover_id}: {msg.payload.nr_amostras} amostras.")

                # TIPO 2: Rover terminou Missão
                elif msg.tipo == 2:
                    print(f"[NAVE] CONCLUSÃO: {rover_id} terminou a missão com sucesso!")

        except KeyboardInterrupt:
            print("\nA desligar Nave...")
            ml.close()
            break
        except Exception as e:
            print(f"[NAVE] Erro no loop principal: {e}")


if __name__ == "__main__":
    main()