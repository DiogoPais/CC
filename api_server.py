import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from este.Comunicacao.Telemetria.telemetry_server import telemetry_state
from este.Comunicacao.mission_store import mission_state

HOST = "10.0.6.10"
PORT = 8000

class SimpleAPI(BaseHTTPRequestHandler):

    def _send_json(self, data, code=200):
        data_bytes = json.dumps(data).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data_bytes)))
        self.end_headers()
        self.wfile.write(data_bytes)

    def do_GET(self):
        path = self.path

        # /ping
        if path == "/ping":
            return self._send_json({"status": "ok"})

        # /telemetry
        elif path == "/telemetry":
            return self._send_json(telemetry_state)

        # /rovers
        elif path == "/rovers":
            rovers = []
            for rover_id, state in telemetry_state.items():
                rovers.append({
                    "rover_id": rover_id,
                    "pos": state.get("pos"),
                    "estado": state.get("estado")
                })
            return self._send_json(rovers)

        # /missions
        elif path == "/missions":
            missions = []
            for data in mission_state.values():
                missions.append({
                    "mission_id": data["mission_id"],
                    "rover_id": data["rover_id"],
                    "type": data["type"],
                    "status": data["status"],
                    "target_coords": data["target_coords"],
                    "updates_count": len(data["updates"])
                })
            return self._send_json(missions)

        # /missions/<id>
        elif path.startswith("/missions/"):
            mid = path.split("/")[-1]
            mission = mission_state.get(mid)

            if mission is None:
                return self._send_json({"error": "Missão não encontrada"}, 404)

            return self._send_json(mission)

        else:
            return self._send_json({"error": "endpoint não existe"}, 404)


if __name__ == "__main__":
    print(f"[API] Servidor HTTP a correr em {HOST}:{PORT}")
    server = HTTPServer((HOST, PORT), SimpleAPI)
    server.serve_forever()
