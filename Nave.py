import threading
import time
import json
import random
from mission_link import MissionLinkProtocol
from missons import ColetaAmostras, CapturaImagens, AnaliseAmbiental
from mensagem import Mensagem
from telemetry_server import start_telemetry_server
from mission_store import register_mission_message, register_update_message, register_final_message

IP_NAVE = "0.0.0.0"
PORTA_UDP = 8888
PORTA_TCP = 9000

# Fila para armazenar as missões lidas do ficheiro de configuração
fila_missoes = []
# Contador para gerar IDs únicos nas missões aleatórias
contador_aleatorio = 1

def carregar_missoes_locais():
    """Lê o ficheiro 'missoes_config.json' e carrega para a memória."""
    global fila_missoes
    try:
        with open("missoes_config.json", "r") as f:
            dados = json.load(f)
        
        for m in dados:
            mid = m["id"]
            coords = tuple(m["coords"])
            tempo = m["tempo"]
            up_interval = m["update_interval"]
            tipo = m["tipo"]
            param = m.get("parametro") 

            if tipo == "coleta":
                obj = ColetaAmostras(mid, coords, tempo, up_interval, param)
            elif tipo == "fotos":
                obj = CapturaImagens(mid, coords, tempo, up_interval, int(param))
            elif tipo == "ambiental":
                obj = AnaliseAmbiental(mid, coords, tempo, up_interval)
            
            fila_missoes.append(obj)
        
        print(f"[NAVE] {len(fila_missoes)} missões predefinidas carregadas.")

    except FileNotFoundError:
        print("[NAVE] 'missoes_config.json' não encontrado. A iniciar em modo 100% aleatório.")
    except Exception as e:
        print(f"[NAVE] Erro ao ler configuração: {e}")

def gerar_missao_aleatoria(rover_id):
    """Gera uma missão aleatória válida (Coleta, Fotos ou Ambiental)."""
    global contador_aleatorio
    
    # 1. Gerar ID e Coordenadas
    mid = f"M-RND-{contador_aleatorio:03d}"
    contador_aleatorio += 1
    
    # Coordenadas aleatórias (ex: entre 0 e 50 para não irem muito longe)
    x = random.randint(0, 50)
    y = random.randint(0, 50)
    coords = (x, y)
    
    # Tempo e Update (ex: 30 a 60 segundos)
    tempo = random.randint(30, 60)
    update = 5 # segundos

    # 2. Escolher o Tipo de Missão (0=Coleta, 1=Fotos, 2=Ambiental)
    escolha = random.choice(["coleta", "fotos", "ambiental"])

    if escolha == "coleta":
        tipo_amostra = random.choice(["Rochas", "Solo", "Gelo", "Poeira"])
        return ColetaAmostras(mid, coords, tempo, update, tipo_amostra)

    elif escolha == "fotos":
        max_fotos = random.randint(3, 10)
        return CapturaImagens(mid, coords, tempo, update, max_fotos)

    elif escolha == "ambiental":
        return AnaliseAmbiental(mid, coords, tempo, update)

def main():
    # 1. Tenta carregar missões do JSON (Se existirem)
    carregar_missoes_locais()

    # 2. Iniciar Telemetria (TCP)
    t_tcp = threading.Thread(target=start_telemetry_server, args=(IP_NAVE, PORTA_TCP))
    t_tcp.daemon = True
    t_tcp.start()

    # 3. Iniciar MissionLink (UDP)
    ml = MissionLinkProtocol(IP_NAVE, PORTA_UDP, role='server')
    print(f"[NAVE] Sistema de Missão (UDP) a ouvir na porta {PORTA_UDP}...")

    while True:
        try:
            msg, addr = ml.listen_packet()

            if msg:
                rover_id = msg.rover_id

                # --- TIPO 3: PEDIDO DE MISSÃO ---
                if msg.tipo == 3:
                    print(f"[NAVE] Pedido de missão recebido de {rover_id}")
                    
                    # LÓGICA DE DECISÃO: Predefinida vs Aleatória
                    if len(fila_missoes) > 0:
                        missao_atual = fila_missoes.pop(0)
                        origem = "PREDEFINIDA"
                    else:
                        missao_atual = gerar_missao_aleatoria(rover_id)
                        origem = "ALEATORIA"

                    # Envia a missão
                    resposta = Mensagem(0, rover_id, msg.seq + 1, time.strftime("%d/%m/%Y-%H:%M:%S"), missao_atual)
                    ml.send(resposta, addr)
                    
                    # Guarda no Store
                    register_mission_message(resposta)
                    print(f"[NAVE] Missão {missao_atual.misson_id} ({origem}) atribuída a {rover_id}")

                # --- TIPO 1: UPDATE ---
                elif msg.tipo == 1:
                    print(f"[NAVE] Update recebido de {rover_id}")
                    register_update_message(msg)

                # --- TIPO 2: FINAL ---
                elif msg.tipo == 2:
                    print(f"[NAVE] Conclusão recebida de {rover_id}")
                    register_final_message(msg)

        except KeyboardInterrupt:
            print("\nA desligar Nave...")
            ml.close()
            break
        except Exception as e:
            print(f"[NAVE] Erro no loop principal: {e}")

if __name__ == "__main__":
    main()