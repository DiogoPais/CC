from flask import Flask, jsonify
from telemetry_server import telemetry_state

app = Flask(__name__)

@app.get("/telemetry")
def get_telemetry():
    return jsonify(telemetry_state)

@app.get("/rovers")
def get_rovers():
    return jsonify(list(telemetry_state.keys()))

@app.get("/ping")
def ping():
    return {"status": "ok"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
