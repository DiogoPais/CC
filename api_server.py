from flask import Flask, jsonify
from telemetry_server import telemetry_state

app = Flask(__name__)

# =========================================================
# 1.1. ESTRUTURA DE DADOS SIMULADA PARA MISSÕES (MISSION STATE)
#
# NOTA: Na implementação final, esta estrutura será atualizada 
# pelo MissionLink Server do seu colega, não aqui.
# =========================================================

# Dicionário global para guardar o estado das missões
mission_state = {
    "M-01": {
        "mission_id": "M-01",
        "rover_id": "R-01",
        "type": "ColetaAmostras",
        "status": "Active",
        "start_time": "25/11/2025-10:00:00",
        "target_coords": [50, 60],
        "updates": [
            {"seq": 1, "timestamp": "25/11/2025-10:00:10", "payload": {"nr_amostras": 1, "coordenadas": [51, 61]}},
            {"seq": 2, "timestamp": "25/11/2025-10:00:20", "payload": {"nr_amostras": 2, "coordenadas": [52, 62]}}
        ],
        "final_result": None
    },
    "M-02": {
        "mission_id": "M-02",
        "rover_id": "R-02",
        "type": "CapturaImagens",
        "status": "Completed",
        "start_time": "25/11/2025-09:30:00",
        "target_coords": [10, 20],
        "updates": [
            {"seq": 1, "timestamp": "25/11/2025-09:30:10", "payload": {"nr_imagens": 1, "coordenadas": [11, 21]}},
            {"seq": 3, "timestamp": "25/11/2025-09:30:30", "payload": {"nr_imagens": 3, "coordenadas": [13, 23]}}
        ],
        "final_result": {"nr_imagens_final": 3, "images": ["img_01", "img_02", "img_03"]},
        "end_time": "25/11/2025-09:30:35"
    }
}

# =========================================================
# ENDPOINTS DE TELEMETRIA (JÁ EXISTENTES)
# =========================================================

@app.get("/telemetry")
def get_telemetry():
    # 1.3. Garante que a telemetria continua a funcionar
    return jsonify(telemetry_state)

@app.get("/rovers")
def get_rovers():
    return jsonify(list(telemetry_state.keys()))

@app.get("/ping")
def ping():
    return {"status": "ok"}

# =========================================================
# 1.2. NOVAS ENDPOINTS DE OBSERVAÇÃO DE MISSÕES
# =========================================================

@app.get("/missions")
def get_missions():
    """Devolve a lista resumida de todas as missões (Ativas e Concluídas)."""
    
    mission_list = []
    for data in mission_state.values():
        # Cria um resumo da missão
        summary = {
            "mission_id": data["mission_id"],
            "rover_id": data["rover_id"],
            "type": data["type"],
            "status": data["status"],
            "target_coords": data["target_coords"],
            "updates_count": len(data["updates"]),
            "latest_update_time": data["updates"][-1]["timestamp"] if data["updates"] else "N/A"
        }
        mission_list.append(summary)
        
    return jsonify(mission_list)

@app.get("/missions/<mission_id>/updates")
def get_mission_updates(mission_id):
    """Devolve o update mais recente para a missão especificada."""
    
    if mission_id not in mission_state:
        # Resposta 404 se a missão não for encontrada
        return jsonify({"error": f"Missão com ID '{mission_id}' não encontrada."}), 404
        
    mission = mission_state[mission_id]
    
    if not mission["updates"]:
        return jsonify({"message": f"Missão '{mission_id}' ainda não tem updates."}), 200
        
    # Melhoria: Devolve o último update
    latest_update = mission["updates"][-1]
    
    response_data = {
        "mission_id": mission_id,
        "rover_id": mission["rover_id"],
        "status": mission["status"],
        "latest_update": latest_update
    }
    
    return jsonify(response_data)

# =========================================================

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)