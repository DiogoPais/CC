import requests
import time
import os

NAVEMA_IP = "10.0.1.10"   # muda para o IP da tua Nave-Mãe no CORE
PORT = 8000               # porta usada pela tua API Flask
BASE = f"http://{NAVEMA_IP}:{PORT}"

def clear():
    os.system("clear" if os.name != "nt" else "cls")

def fetch(path):
    try:
        r = requests.get(BASE + path, timeout=1.5)
        return r.json()
    except Exception as e:
        return {"error": str(e)}

def show_rovers(rover_list):
    print("===== ESTADO DOS ROVERS =====")
    for r in rover_list:
        print(f"Rover: {r['rover_id']}")
        print(f"  Posição: {r['pos']}")
        print(f"  Estado: {r['estado']}")
        print()

def show_telemetry(telemetry):
    print("===== TELEMETRIA =====")
    for rid, t in telemetry.items():
        print(f"Rover: {rid}")
        print(f"  Timestamp: {t['timestamp']}")
        print(f"  Bateria: {t['bateria']}%")
        print(f"  Velocidade: {t['velocidade']}")
        print(f"  Temperatura: {t['temp']}")
        print(f"  Estado: {t['estado']}")
        print()

def show_missions(missions):
    print("===== MISSÕES =====")
    for m in missions:
        print(f"Missão: {m['mission_id']}")
        print(f"  Rover: {m['rover_id']}")
        print(f"  Tipo: {m['type']}")
        print(f"  Status: {m['status']}")
        print(f"  Coordenadas alvo: {m['target_coords']}")
        print(f"  Updates recebidos: {m['updates_count']}")
        print()

def main():
    print("=== GROUND CONTROL ATIVO ===")
    time.sleep(1)

    while True:
        clear()

        print("### A contactar Nave-Mãe...\n")

        rovers = fetch("/rovers")
        telemetry = fetch("/telemetry")
        missions = fetch("/missions")

        if "error" in str(rovers):
            print("Erro ao contactar Nave-Mãe. A tentar novamente...")
        else:
            show_rovers(rovers)

        if "error" not in str(telemetry):
            show_telemetry(telemetry)

        if "error" not in str(missions):
            show_missions(missions)

        print("\n(Atualização automática a cada 2 segundos)")
        time.sleep(2)

if __name__ == "__main__":
    main()
