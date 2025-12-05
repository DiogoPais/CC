import socket
import threading
from mission_ser import deserialize_telemetria

telemetry_state = {}


def handle_rover(conn, addr):
    print(f"[TCP] Nova conexão de telemetria: {addr}")

    while True:
        try:
            data = conn.recv(1024)
            if not data:
                break

            try:
                tele = deserialize_telemetria(data)
            except Exception as e:
                print(f"[TELEMETRIA] Pacote inválido de {addr}: {e}")
                continue  # não guardar lixo
            
            telemetry_state[tele.rover_id] = {
                "timestamp": tele.timestamp,
                "bateria": tele.bateria,
                "pos": tele.coordenadas,
                "velocidade": tele.velocidade,
                "temp": tele.temperatura,
                "estado": tele.estado
            }

            print(f"[TELEMETRIA] {tele.rover_id} | Bat: {tele.bateria}% "
                  f"| Pos: {tele.coordenadas} | Estado: {tele.estado}")

        except Exception as e:
            print(f"[TCP] Erro com {addr}: {e}")
            break

    print(f"[TCP] Desconectado: {addr}")
    conn.close()



def start_telemetry_server(host="0.0.0.0", port=9000):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        server.bind((host, port))
        server.listen(5)
        print(f"[SERVIDOR TCP] TelemetryStream a ouvir na porta {port}...")

        while True:
            conn, addr = server.accept()
            # Cria uma thread para cada Rover que se conectar
            thread = threading.Thread(target=handle_rover, args=(conn, addr))
            thread.daemon = True
            thread.start()

    except Exception as e:
        print(f"[SERVIDOR TCP] Erro fatal: {e}")
    finally:
        server.close()


if __name__ == "__main__":
    start_telemetry_server()