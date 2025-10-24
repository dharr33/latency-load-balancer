# Simulator Backend

Minimal Flask + Socket.IO server that feeds the frontend live metrics and exposes control endpoints.

## Setup

```bash
cd backend
python -m venv .venv
# Windows PowerShell
. .venv\Scripts\Activate.ps1

# Upgrade build tooling first (fixes setuptools build errors)
pip install --upgrade pip setuptools wheel

# Install minimal backend deps
pip install -r requirements.txt

# (Optional) Install RL extras if you want SB3 models enabled
# CPU-only torch wheel recommended unless you have CUDA
# You may need the PyTorch index URL for +cpu wheels
# pip install -r requirements-rl.txt --extra-index-url https://download.pytorch.org/whl/cpu

python sim_server.py
```

It will serve on http://localhost:5000 with WebSocket at `/ws`.

## Endpoints
- GET /health → 200 OK
- GET /policies → string[]
- GET /policy → { active: string }
- POST /policy body { policy: string }
- GET /sim/status → { running, rate, edgeCongestion, cloudCongestion }
- POST /sim/start body { rate, edgeCongestion, cloudCongestion }
- POST /sim/stop

Integrate your RL policy selection inside `Simulator.choose_latency` and/or emit richer state from the main loop.

## Troubleshooting

- BackendUnavailable: Cannot import 'setuptools.build_meta'
  - Cause: old pip/setuptools/wheel
  - Fix: `pip install --upgrade pip setuptools wheel`

- Torch install issues on Windows
  - Use CPU wheels: `pip install torch==2.1.0+cpu --extra-index-url https://download.pytorch.org/whl/cpu`
  - Or install via official selector at https://pytorch.org
