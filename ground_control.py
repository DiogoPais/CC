import socket
import struct
import time
import threading
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from este.Comunicacao.Mensagens.serializer import deserialize_snapshot

NAVEMA_IP = "10.0.6.10"
PORT = 8000

ESTADO_ATUAL = {
    "telemetry": {},
    "missions": []
}
data_lock = threading.Lock()

def network_listener():
    global ESTADO_ATUAL

    while True:
        s = None
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(5)
            s.connect((NAVEMA_IP, PORT))
            s.settimeout(None)

            while True:
                raw_len = s.recv(4)
                if not raw_len: break
                msg_len = struct.unpack('>I', raw_len)[0]

                data = b''
                while len(data) < msg_len:
                    chunk = s.recv(msg_len - len(data))
                    if not chunk: break
                    data += chunk

                if len(data) != msg_len: break

                snapshot = deserialize_snapshot(data)

                with data_lock:
                    ESTADO_ATUAL = snapshot

        except Exception:
            time.sleep(2)
            if s: s.close()



def ver_rovers():
    print("=== ESTADO DOS ROVERS ===")

    with data_lock:
        tele = ESTADO_ATUAL["telemetry"]

        if not tele:
            print("\n[!] Nenhum dado de telemetria recebido ainda.")
        else:
            print(f"\n{'ID':<10} | {'BAT':<6} | {'TEMP':<6} | {'POS':<12} | {'ESTADO'}")
            print("-" * 60)
            for rid, t in tele.items():
                print(f"{rid:<10} | {t.bateria:.0f}%   | {t.temperatura:.0f}C   | {t.coordenadas} | {t.estado}")

    input("\n[Enter] Voltar ao menu...")


def ver_missoes():
    print("===  HISTÓRICO E MISSÕES ATIVAS ===")

    with data_lock:
        missoes = ESTADO_ATUAL["missions"]

        if not missoes:
            print("\n[!] Nenhuma missão registada.")
        else:
            print(f"\n{'ID':<12} | {'Rover':<10} | {'Tipo':<15} | {'Status'}")
            print("-" * 60)
            for m in reversed(missoes):
                print(f"{m['id']:<12} | {m['rover']:<10} | {m['type']:<15} | {m['status']}")

    input("\n[Enter] Voltar ao menu...")


def ver_detalhe_missao():
    mid_alvo = input("\nDigite o ID da Missão: ").strip()

    found = None
    with data_lock:
        for m in ESTADO_ATUAL["missions"]:
            if m['id'] == mid_alvo:
                found = m
                break

    if found:
        print(f"\n--- Detalhes de {found['id']} ---")
        print(f"Rover Responsável: {found['rover']}")
        print(f"Tipo de Missão:    {found['type']}")
        print(f"Estado Atual:      {found['status']}")
        print(f"Updates Recebidos: {found['updates']}")
    else:
        print(f"\n[!] Missão {mid_alvo} não encontrada no histórico local.")

    input("\n[Enter] Voltar ao menu...")

def main():
    t = threading.Thread(target=network_listener)
    t.daemon = True
    t.start()

    print("Conectando à Nave Mãe... Aguarde...")
    time.sleep(1)

    while True:
        print("╔════════════════════════════════════╗")
        print("║           GROUND CONTROL           ║")
        print("╠════════════════════════════════════╣")
        print("║  1 - Ver Estado dos Rovers         ║")
        print("║  2 - Ver Lista de Missões          ║")
        print("║  3 - Detalhes de uma Missão        ║")
        print("║  0 - Sair                          ║")
        print("╚════════════════════════════════════╝")

        opcao = input("Opção > ").strip()

        if opcao == "1":
            ver_rovers()
        elif opcao == "2":
            ver_missoes()
        elif opcao == "3":
            ver_detalhe_missao()
        elif opcao == "0":
            print("A desligar Ground Control...")
            break
        else:
            input("Opção inválida. [Enter] para continuar...")


if __name__ == "__main__":
    main()