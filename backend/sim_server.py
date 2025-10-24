from __future__ import annotations

import os
import sys
import time
import threading
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO
import logging

# Add parent directory to path to import RL models
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cloud_edge_simulator import CloudEdgeSimulator


app = Flask(__name__)
CORS(app)
sio = SocketIO(app, cors_allowed_origins='*', path='/ws')

# Simple console logging so you can see activity in the terminal
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)
log = logging.getLogger("sim_server")

# Initialize the integrated simulator
sim = CloudEdgeSimulator()

# Track how many metric frames have been emitted (to throttle console output)
_metrics_emitted = 0

# Override the emit_metrics method to use SocketIO
def emit_metrics(edge_latency: float, cloud_latency: float, decision_latency: float):
    ts = int(time.time() * 1000)
    
    # Emit basic metrics
    sio.emit('metrics', {
        'timestamp': ts,
        'edgeLatencyMs': edge_latency,
        'cloudLatencyMs': cloud_latency,
        'decisionLatencyMs': decision_latency,
    })
    
    # Emit enhanced node data
    sio.emit('nodes', sim.get_nodes())
    
    # Emit QoS metrics
    sio.emit('qos_metrics', sim.get_status()['qosMetrics'])
    
    # Emit adaptive policies data
    sio.emit('adaptive_policies', sim.get_status()['adaptivePolicies'])
    
    # Emit cloud services data
    sio.emit('cloud_services', sim.get_cloud_services())
    
    # Log a periodic heartbeat so you see activity in the terminal
    global _metrics_emitted
    _metrics_emitted += 1
    if _metrics_emitted % 20 == 0:
        log.info(f"metrics heartbeat #{_metrics_emitted}: edge={edge_latency:.1f}ms cloud={cloud_latency:.1f}ms decided={decision_latency:.1f}ms")

sim._emit_metrics = emit_metrics


@app.get('/health')
def health():
	log.info("GET /health -> ok")
	return 'ok', 200


@app.get('/policies')
def get_policies():
	log.info("GET /policies")
	return jsonify(['RL-Agent', 'LeastLatency', 'RoundRobin', 'CostOptimized', 'QoS-Aware'])


@app.get('/policy')
def get_policy():
	log.info(f"GET /policy -> {sim.policy}")
	return jsonify({'active': sim.policy})


@app.post('/policy')
def set_policy():
	data = request.get_json() or {}
	policy = data.get('policy', 'RL-Agent')
	sim.set_policy(str(policy))
	log.info(f"POST /policy -> {sim.policy}")
	return jsonify({'ok': True, 'active': sim.policy})


@app.get('/sim/status')
def sim_status():
	log.info("GET /sim/status")
	return jsonify(sim.get_status())


@app.post('/sim/start')
def sim_start():
	data = request.get_json() or {}
	rate = int(data.get('rate', 50))
	edge_c = float(data.get('edgeCongestion', 0.2))
	cloud_c = float(data.get('cloudCongestion', 0.1))
	sim.start(rate, edge_c, cloud_c)
	log.info(f"POST /sim/start rate={rate} edgeCong={edge_c} cloudCong={cloud_c}")
	return jsonify({'running': True, 'status': sim.get_status()})


@app.post('/sim/stop')
def sim_stop():
	sim.stop()
	log.info("POST /sim/stop -> stopped")
	return jsonify({'running': False, 'status': sim.get_status()})


 


@sio.on('connect')
def _on_connect():
    log.info("WebSocket client connected")


@sio.on('disconnect')
def _on_disconnect():
    log.info("WebSocket client disconnected")


if __name__ == '__main__':
	log.info("Starting Flask-SocketIO server on http://localhost:5000 (ws path=/ws)")
	sio.run(app, host='0.0.0.0', port=5000)

