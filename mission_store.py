import json
import os
from typing import Dict, Any
from mensagem import Mensagem
from missons import ColetaAmostras, CapturaImagens, AnaliseAmbiental
from update import UpdateAmostras, UpdateImagens, UpdateAmbiental
from final import FinalAmostras, FinalImagens, FinalAmbiental

# Dicionário em memória
mission_state: Dict[str, Dict[str, Any]] = {}

# Nome dos ficheiros/pastas
DB_FILE = "historico_missoes.json"
IMG_FOLDER = "imagens_recebidas"

# Garantir que a pasta de imagens existe
if not os.path.exists(IMG_FOLDER):
    os.makedirs(IMG_FOLDER)

def save_to_disk():
    """Guarda o estado atual (mission_state) no ficheiro JSON."""
    try:
        with open(DB_FILE, 'w') as f:
            json.dump(mission_state, f, indent=4)
        print(f"[STORE] Dados persistidos em {DB_FILE}")
    except Exception as e:
        print(f"[STORE] Erro ao guardar JSON: {e}")

def register_mission_message(msg: Mensagem):
    """Regista o envio de uma missão (Tipo 0)."""
    m = msg.payload
    mid = m.misson_id

    # Determinar tipo string para o JSON
    if isinstance(m, ColetaAmostras): mtype = "ColetaAmostras"
    elif isinstance(m, CapturaImagens): mtype = "CapturaImagens"
    elif isinstance(m, AnaliseAmbiental): mtype = "AnaliseAmbiental"
    else: mtype = "Desconhecido"

    mission_state[mid] = {
        "mission_id": mid,
        "rover_id": msg.rover_id,
        "type": mtype,
        "status": "Active",
        "start_time": msg.timestamp,
        "target_coords": list(m.coordenadas),
        "updates": [],
        "final_result": None
    }
    
    # Opcional: guardar logo o estado inicial
    save_to_disk()

def register_update_message(msg: Mensagem):
    """Regista um update (Tipo 1)."""
    u = msg.payload
    mid = u.misson_id

    # Caso receba update antes do registo inicial (ex: reinicio da nave)
    if mid not in mission_state:
        mission_state[mid] = {
            "mission_id": mid,
            "rover_id": msg.rover_id,
            "status": "Active (Recovered)",
            "updates": []
        }

    payload = {"timestamp": msg.timestamp}

    if isinstance(u, UpdateAmostras):
        payload["kind"] = "UpdateAmostras"
        payload["nr_amostras"] = u.nr_amostras
        payload["pos"] = list(u.coordenadas)
    elif isinstance(u, UpdateImagens):
        payload["kind"] = "UpdateImagens"
        payload["nr_imagens"] = u.nr_imagens
        payload["pos"] = list(u.coordenadas)
    elif isinstance(u, UpdateAmbiental):
        payload["kind"] = "UpdateAmbiental"
        payload["temperatura"] = u.temperatura
        payload["pressao"] = u.pressao
        payload["umidade"] = u.umidade
        payload["pos"] = list(u.coordenadas)

    mission_state[mid]["updates"].append(payload)
    # Nota: Não fazemos save_to_disk aqui para não massacrar o disco a cada update

def register_final_message(msg: Mensagem):
    """Regista a conclusão (Tipo 2) e guarda imagens se existirem."""
    f = msg.payload
    mid = f.mission_id

    if mid not in mission_state:
        mission_state[mid] = {"mission_id": mid, "updates": []}

    result = {"timestamp": msg.timestamp}

    if isinstance(f, FinalAmostras):
        result["kind"] = "FinalAmostras"
        result["total_amostras"] = f.nr_amostras

    elif isinstance(f, FinalImagens):
        result["kind"] = "FinalImagens"
        result["total_fotos"] = len(f.imagens)
        saved_files = []
        
        # Salvar os bytes das imagens como ficheiros .png reais
        for i, img_bytes in enumerate(f.imagens):
            filename = f"{mid}_foto_{i+1}.png"
            filepath = os.path.join(IMG_FOLDER, filename)
            try:
                with open(filepath, "wb") as img_file:
                    img_file.write(img_bytes)
                saved_files.append(filename)
            except Exception as e:
                print(f"[STORE] Erro ao salvar imagem {filename}: {e}")
        
        result["ficheiros_imagens"] = saved_files

    elif isinstance(f, FinalAmbiental):
        result["kind"] = "FinalAmbiental"
        result["log_temperatura"] = f.lista_temperatura
        result["log_pressao"] = f.lista_pressao
        result["log_umidade"] = f.lista_umidade

    mission_state[mid]["final_result"] = result
    mission_state[mid]["status"] = "Completed"
    mission_state[mid]["end_time"] = msg.timestamp

    # IMPORTANTE: Guardar tudo em disco agora que a missão acabou
    save_to_disk()