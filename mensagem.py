class Mensagem:
    def __init__(self, tipo, rover_id, seq, timestamp, payload):
        self.tipo = tipo
        self.rover_id = rover_id
        self.seq = seq
        self.timestamp = timestamp
        self.payload = payload