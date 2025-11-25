# mission_store.py
from typing import Dict, Any
from mensagem import Mensagem
from missons import ColetaAmostras, CapturaImagens, AnaliseAmbiental

mission_state: Dict[str, Dict[str, Any]] = {}

def register_mission_message(msg: Mensagem):
    m = msg.payload
    mid = m.misson_id

    if isinstance(m, ColetaAmostras):
        mtype = "ColetaAmostras"
    elif isinstance(m, CapturaImagens):
        mtype = "CapturaImagens"
    elif isinstance(m, AnaliseAmbiental):
        mtype = "AnaliseAmbiental"
    else:
        mtype = "Desconhecido"

    mission_state[mid] = {
        "mission_id": mid,
        "rover_id": m.rover_id,
        "type": mtype,
        "status": "Active",
        "start_time": msg.timestamp,
        "target_coords": list(m.coordenadas),
        "updates": [],
        "final_result": None
    }

def register_update_message(msg: Mensagem):
    u = msg.payload
    mid = u.misson_id

    if mid not in mission_state:
        mission_state[mid] = {
            "mission_id": mid,
            "rover_id": msg.rover_id,
            "type": "Desconhecido",
            "status": "Active",
            "start_time": msg.timestamp,
            "target_coords": None,
            "updates": [],
            "final_result": None
        }

    payload = {"timestamp": msg.timestamp}

    from update import UpdateAmostras, UpdateImagens, UpdateAmbiental
    if isinstance(u, UpdateAmostras):
        payload["kind"] = "UpdateAmostras"
        payload["nr_amostras"] = u.nr_amostras
        payload["coordenadas"] = list(u.coordenadas)
    elif isinstance(u, UpdateImagens):
        payload["kind"] = "UpdateImagens"
        payload["nr_imagens"] = u.nr_imagens
        payload["coordenadas"] = list(u.coordenadas)
    elif isinstance(u, UpdateAmbiental):
        payload["kind"] = "UpdateAmbiental"
        payload["temperatura"] = u.temperatura
        payload["pressao"] = u.pressao
        payload["umidade"] = u.umidade
        payload["coordenadas"] = list(u.coordenadas)
    else:
        payload["kind"] = "UpdateDesconhecido"

    mission_state[mid]["updates"].append(payload)

def register_final_message(msg: Mensagem):
    f = msg.payload
    mid = f.mission_id

    if mid not in mission_state:
        mission_state[mid] = {
            "mission_id": mid,
            "rover_id": msg.rover_id,
            "type": "Desconhecido",
            "status": "Active",
            "start_time": None,
            "target_coords": None,
            "updates": [],
            "final_result": None
        }

    from final import FinalAmostras, FinalImagens, FinalAmbiental
    result = {"timestamp": msg.timestamp}

    if isinstance(f, FinalAmostras):
        result["kind"] = "FinalAmostras"
        result["nr_amostras"] = f.nr_amostras
    elif isinstance(f, FinalImagens):
        result["kind"] = "FinalImagens"
        result["nr_imagens_final"] = len(f.imagens)
    elif isinstance(f, FinalAmbiental):
        result["kind"] = "FinalAmbiental"
        result["lista_temperatura"] = f.lista_temperatura
        result["lista_pressao"] = f.lista_pressao
        result["lista_umidade"] = f.lista_umidade
    else:
        result["kind"] = "FinalDesconhecido"

    mission_state[mid]["final_result"] = result
    mission_state[mid]["status"] = "Completed"
    mission_state[mid]["end_time"] = msg.timestamp
