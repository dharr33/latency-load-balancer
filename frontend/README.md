# Latency-Aware Load Balancer UI

React + Vite (TypeScript) frontend for a latency-aware cloud/edge load balancer with RL policy support.

## Run locally

```bash
cd frontend
npm install
npm run dev
```

- Open http://localhost:5173
- Configure backend URL on the Settings page or via `.env`:

```bash
VITE_API_BASE_URL=http://localhost:5000
```

## Features
- Dashboard: live latency charts, node health/load
- Policies: select RoundRobin / LeastLatency / RL-Agent
- Simulator: start/stop traffic and set congestion
- Settings: configure API base URL, connectivity check

## Expected backend endpoints
- GET /health → 200 OK
- GET /policies → string[]
- GET /policy → { active: string }
- POST /policy body { policy: string }
- POST /sim/start body { rate, edgeCongestion, cloudCongestion }
- POST /sim/stop
- WebSocket at ws path (/ws) emitting:
  - metrics { timestamp, edgeLatencyMs, cloudLatencyMs, decisionLatencyMs }
  - nodes [{ name, role, load, latencyMs, status }]

## Edge/Cloud Simulator Options
If you don’t have a backend yet, you can:
- Extend your Python project to expose Flask endpoints + Socket.IO that wrap `load_balancer.py`, `request_gen.py`, and RL agents.
- Or run a lightweight mock server (Flask) that emits synthetic metrics.

### Minimal Flask+SocketIO sketch
```python
from flask import Flask, request, jsonify
from flask_socketio import SocketIO
import time, threading, random

app = Flask(__name__)
sio = SocketIO(app, cors_allowed_origins='*', path='/ws')

running = False
rate = 50
edge_c, cloud_c = 0.2, 0.1

def loop():
    while running:
        ts = int(time.time()*1000)
        edge = 10 + edge_c*100 + random.random()*10
        cloud = 30 + cloud_c*150 + random.random()*15
        decided = min(edge, cloud)  # placeholder for RL decision
        sio.emit('metrics', {
            'timestamp': ts, 'edgeLatencyMs': edge,
            'cloudLatencyMs': cloud, 'decisionLatencyMs': decided
        })
        sio.emit('nodes', [
            {'name':'edge-1','role':'edge','load':min(1.0, edge_c+random.random()*0.2),'latencyMs':edge,'status':'online'},
            {'name':'cloud-1','role':'cloud','load':min(1.0, cloud_c+random.random()*0.2),'latencyMs':cloud,'status':'online'},
        ])
        sio.sleep(max(0.2, 1.0/rate))

@app.get('/health')
def health():
    return 'ok', 200

@app.get('/policies')
def policies():
    return jsonify(['RoundRobin','LeastLatency','RL-Agent'])

@app.get('/policy')
def get_policy():
    return jsonify({'active':'RL-Agent'})

@app.post('/policy')
def set_policy():
    data = request.get_json()
    return jsonify({'ok': True})

@app.post('/sim/start')
def sim_start():
    global running, rate, edge_c, cloud_c
    data = request.get_json() or {}
    rate = int(data.get('rate', 50))
    edge_c = float(data.get('edgeCongestion', 0.2))
    cloud_c = float(data.get('cloudCongestion', 0.1))
    if not running:
        running = True
        threading.Thread(target=loop, daemon=True).start()
    return jsonify({'running': True})

@app.post('/sim/stop')
def sim_stop():
    global running
    running = False
    return jsonify({'running': False})

if __name__ == '__main__':
    sio.run(app, host='0.0.0.0', port=5000)
```

Integrate with your RL agents by replacing `decided` with the action result from your policy and connecting to `request_gen.py` and `load_balancer.py`.