import socket
import threading

# Guarda o estado de todos os rovers
telemetry_state = {}

def handle_rover(conn, addr):
    print(f"[CONEXÃO] Rover ligado: {addr}")

    while True:
        try:
            data = conn.recv(1024)
            if not data:
                break

            msg = data.decode()
            rover_id, x, y, estado = msg.split(",")

            telemetry_state[rover_id] = {
                "pos": (int(x), int(y)),
                "estado": estado
            }

            print(f"[TELEMETRIA] {telemetry_state[rover_id]}")

        except Exception as e:
            print("Erro:", e)
            break

    print(f"[DESCONECTADO] Rover {addr}")
    conn.close()


def main():
    HOST = "0.0.0.0"
    PORT = 9000  # porta de telemetria

    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind((HOST, PORT))
    s.listen(5)

    print(f"[SERVIDOR] TelemetryStream a correr na porta {PORT}...")

    while True:
        conn, addr = s.accept()
        thread = threading.Thread(target=handle_rover, args=(conn, addr))
        thread.start()

if __name__ == "__main__":
    main()
