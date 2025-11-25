from flask import Flask, jsonify
from telemetry_server import telemetry_state
from mission_store import mission_state

app = Flask(__name__)

@app.get("/telemetry")
def get_telemetry():
    return jsonify(telemetry_state)

@app.get("/rovers")
def get_rovers():
    rovers = []
    for rover_id, state in telemetry_state.items():
        rovers.append({
            "rover_id": rover_id,
            "pos": state.get("pos"),
            "estado": state.get("estado")
        })
    return jsonify(rovers)

@app.get("/missions")
def get_missions():
    mission_list = []
    for data in mission_state.values():
        mission_list.append({
            "mission_id": data["mission_id"],
            "rover_id": data["rover_id"],
            "type": data["type"],
            "status": data["status"],
            "target_coords": data["target_coords"],
            "updates_count": len(data["updates"])
        })
    return jsonify(mission_list)

@app.get("/missions/<mission_id>")
def get_mission_detail(mission_id):
    mission = mission_state.get(mission_id)
    if mission is None:
        return jsonify({"error": f"Missão '{mission_id}' não encontrada."}), 404
    return jsonify(mission)

@app.get("/ping")
def ping():
    return {"status": "ok"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
