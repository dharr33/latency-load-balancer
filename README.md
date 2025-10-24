# Latency-Aware Load Balancer - Complete Project

A full-stack latency-aware load balancing framework that dynamically distributes workloads between cloud and edge systems using reinforcement learning.

## 🏗️ Architecture

- **Frontend**: React + Vite + TypeScript dashboard
- **Backend**: Flask + Socket.IO with integrated RL simulator
- **RL Models**: DQN, PPO, A2C agents for intelligent load balancing
- **Simulation**: Realistic cloud/edge latency modeling

## 🚀 Quick Start

### Option 1: Automated Setup (Recommended)
```bash
python setup.py
```

### Option 2: Manual Setup

#### Backend Setup
```bash
cd backend
python -m venv .venv
# Windows PowerShell
. .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python sim_server.py
```

#### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

## 🎯 Features

### Dashboard
- Real-time latency charts (Edge vs Cloud vs Decision)
- Node health monitoring with load indicators
- Success/failure rate tracking
- Regional node status

### Load Balancing Policies
- **RL-Agent**: Uses trained DQN/PPO/A2C models
- **LeastLatency**: Always chooses lowest latency
- **RoundRobin**: Alternates between edge and cloud

### Traffic Simulator
- Configurable request rate (1-1000 req/s)
- Edge/cloud congestion control
- Realistic latency modeling
- Request size and priority simulation

### Settings
- API endpoint configuration
- Backend connectivity testing
- Policy management

## 🧠 RL Integration

The system integrates your existing RL models:

- **Models**: DQN, PPO, A2C from `trained_models/`
- **Environment**: Custom `LatencyEnv` with realistic state space
- **Features**: Edge/cloud latency, load, congestion, request characteristics
- **Actions**: Choose edge (0) or cloud (1) for each request

### State Vector (8 features):
1. Edge latency (normalized)
2. Cloud latency (normalized)  
3. Edge load (0-1)
4. Cloud load (0-1)
5. Edge congestion (0-1)
6. Cloud congestion (0-1)
7. Request size (normalized)
8. Request priority (normalized)

## 🌐 API Endpoints

- `GET /health` - Health check
- `GET /policies` - Available policies
- `GET /policy` - Current active policy
- `POST /policy` - Set policy
- `GET /sim/status` - Simulation status
- `POST /sim/start` - Start simulation
- `POST /sim/stop` - Stop simulation
- `WebSocket /ws` - Live metrics stream

## 📊 WebSocket Events

### Metrics
```json
{
  "timestamp": 1234567890,
  "edgeLatencyMs": 25.5,
  "cloudLatencyMs": 45.2,
  "decisionLatencyMs": 25.5
}
```

### Nodes
```json
[
  {
    "name": "edge-us-east",
    "role": "edge",
    "load": 0.3,
    "latencyMs": 25.5,
    "status": "online",
    "capacity": 100,
    "region": "us-east"
  }
]
```

## 🔧 Configuration

### Environment Variables
- `VITE_API_BASE_URL`: Frontend API base URL (default: http://localhost:5000)
- `FLASK_ENV`: Flask environment (development/production)
- `FLASK_DEBUG`: Enable debug mode

### Simulation Parameters
- **Request Rate**: 1-1000 requests per second
- **Edge Congestion**: 0.0-1.0 (affects edge latency)
- **Cloud Congestion**: 0.0-1.0 (affects cloud latency)

## 🎮 Usage

1. **Start Backend**: `python backend/sim_server.py`
2. **Start Frontend**: `npm run dev` in frontend/
3. **Open Dashboard**: http://localhost:5173
4. **Configure Settings**: Set API URL if needed
5. **Start Simulation**: Go to Simulator page, set parameters, click Start
6. **Monitor**: Watch real-time metrics on Dashboard
7. **Switch Policies**: Use Policies page to test different strategies

## 🧪 Training RL Models

To train your own models:

```bash
python train.py
```

This will train DQN, PPO, and A2C models using your existing dataset and save them to `trained_models/`.

## 🔍 Troubleshooting

### Backend Issues
- Check Python version (3.8+ required)
- Ensure all dependencies installed: `pip install -r backend/requirements.txt`
- Verify trained models exist in `trained_models/`

### Frontend Issues  
- Check Node.js version (16+ recommended)
- Clear node_modules: `rm -rf node_modules && npm install`
- Check browser console for errors

### Connection Issues
- Verify backend running on port 5000
- Check CORS settings
- Test API endpoint: `curl http://localhost:5000/health`

## 📁 Project Structure

```
cloud-project/
├── backend/
│   ├── sim_server.py          # Flask + Socket.IO server
│   ├── cloud_edge_simulator.py # Integrated RL simulator
│   ├── requirements.txt        # Python dependencies
│   └── README.md              # Backend documentation
├── frontend/
│   ├── src/
│   │   ├── components/        # React components
│   │   ├── pages/            # Page components
│   │   ├── services/         # API client
│   │   ├── state/            # Zustand store
│   │   └── styles.css        # Global styles
│   ├── package.json          # Node dependencies
│   └── README.md             # Frontend documentation
├── trained_models/           # RL model files
├── setup.py                  # Automated setup script
└── README.md                 # This file
```

## 🎯 Next Steps

1. **Extend RL Models**: Add more sophisticated state features
2. **Real Data Integration**: Connect to actual cloud/edge infrastructure
3. **Advanced Policies**: Implement more complex load balancing strategies
4. **Performance Optimization**: Add caching, connection pooling
5. **Monitoring**: Add Prometheus/Grafana integration
6. **Deployment**: Docker containers, Kubernetes manifests

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.