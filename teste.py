from mensagem import Mensagem
from missons import Missao, ColetaAmostras, CapturaImagens, AnaliseAmbiental
from mission_ser import serialize_message, deserialize_message

def main():
    mission = ColetaAmostras("M-01", "R-01", (1,2), 500, 100, "Pedras")
    mensagem = Mensagem (0, "R-01", 0, "10/12/2025-11:50", mission)

    p = serialize_message(mensagem)

    mi = deserialize_message(p)

    mi.display()

if __name__ == "__main__":
    main()
