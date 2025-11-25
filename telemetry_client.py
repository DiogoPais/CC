import socket
import time
import random

ROVER_ID = "R-01"

def main():
    HOST = "10.0.1.10"
    PORT = 9000

    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((HOST, PORT))

    print("[ROVER] Conectado ao servidor de telemetria")

    while True:
        x = random.randint(0, 100)
        y = random.randint(0, 100)
        estado = random.choice(["em_missao", "idle", "erro"])

        msg = f"{ROVER_ID},{x},{y},{estado}"
        s.send(msg.encode())

        print("[ENVIADO]", msg)
        time.sleep(2)

if __name__ == "__main__":
    main()
