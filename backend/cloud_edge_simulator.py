"""
Enhanced Cloud-Edge Load Balancer Simulator with RL Agents
Demonstrates efficient resource utilization, adaptive load balancing, and QoS optimization
"""

import os
import pickle
import random
import threading
import time
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
import numpy as np
# Optional RL deps; backend should still run without them
try:
    from stable_baselines3 import DQN, PPO, A2C  # type: ignore
except Exception:
    DQN = PPO = A2C = None  # type: ignore
try:
    from sklearn.preprocessing import StandardScaler  # type: ignore
except Exception:
    StandardScaler = None  # type: ignore

@dataclass
class Node:
    name: str
    role: str  # 'edge' | 'cloud'
    base_latency: float  # base latency in ms
    current_load: float  # 0-1
    capacity: int  # requests per second
    region: str
    status: str  # 'online' | 'degraded' | 'offline'
    cpu_usage: float = 0.0
    memory_usage: float = 0.0
    network_utilization: float = 0.0
    cost_per_request: float = 0.0
    energy_efficiency: float = 0.0

@dataclass
class Request:
    id: str
    timestamp: float
    size: int  # request size in KB
    priority: int  # 1-5 priority level
    source_region: str
    service_type: str  # 'compute', 'storage', 'network'
    sla_requirement: float  # max acceptable latency in ms

@dataclass
class QoSMetrics:
    avg_response_time: float = 0.0
    throughput: float = 0.0
    error_rate: float = 0.0
    availability: float = 0.0
    sla_compliance: float = 0.0
    cost_efficiency: float = 0.0
    energy_efficiency: float = 0.0
    resource_utilization: float = 0.0

@dataclass
class AdaptivePolicy:
    name: str
    adaptation_rate: float
    learning_enabled: bool
    performance_history: List[float] = field(default_factory=list)
    adaptation_threshold: float = 0.1

class CloudEdgeSimulator:
    def __init__(self):
        self.nodes: List[Node] = []
        self.running = False
        self.request_rate = 50
        self.edge_congestion = 0.2
        self.cloud_congestion = 0.1
        self.policy = 'RL-Agent'
        self.thread: Optional[threading.Thread] = None
        
        # RL Models
        self.rl_models = {}
        self.scaler = None
        self.feature_names = None
        
        # Enhanced Metrics
        self.qos_metrics = QoSMetrics()
        self.adaptive_policies = {}
        self.performance_history = []
        self.resource_utilization_history = []
        
        # Statistics
        self.total_requests = 0
        self.successful_requests = 0
        self.failed_requests = 0
        self.sla_violations = 0
        self.total_cost = 0.0
        self.total_energy = 0.0
        self.start_time = time.time()
        
        # Cloud Service Integration
        self.cloud_services = {
            'aws_lambda': {'latency': 45, 'cost': 0.000016, 'scalability': 0.9},
            'azure_functions': {'latency': 50, 'cost': 0.000018, 'scalability': 0.85},
            'gcp_cloud_functions': {'latency': 48, 'cost': 0.000017, 'scalability': 0.88},
            'edge_compute': {'latency': 15, 'cost': 0.000025, 'scalability': 0.7}
        }
        
        # Initialize nodes
        self._initialize_nodes()
        
        # Load RL models
        self._load_rl_models()
        
        # Initialize adaptive policies
        self._initialize_adaptive_policies()
    
    def _initialize_nodes(self):
        """Initialize cloud and edge nodes with enhanced characteristics"""
        # Edge nodes (lower latency, lower capacity, higher cost per request)
        edge_nodes = [
            Node("edge-us-east", "edge", 15.0, 0.0, 100, "us-east", "online", 
                 cost_per_request=0.000025, energy_efficiency=0.8),
            Node("edge-us-west", "edge", 18.0, 0.0, 80, "us-west", "online",
                 cost_per_request=0.000026, energy_efficiency=0.75),
            Node("edge-eu-west", "edge", 20.0, 0.0, 90, "eu-west", "online",
                 cost_per_request=0.000024, energy_efficiency=0.82),
            Node("edge-asia-pacific", "edge", 25.0, 0.0, 70, "asia-pacific", "online",
                 cost_per_request=0.000027, energy_efficiency=0.78),
        ]
        
        # Cloud nodes (higher latency, higher capacity, lower cost per request)
        cloud_nodes = [
            Node("cloud-us-central", "cloud", 45.0, 0.0, 500, "us-central", "online",
                 cost_per_request=0.000016, energy_efficiency=0.9),
            Node("cloud-eu-central", "cloud", 50.0, 0.0, 450, "eu-central", "online",
                 cost_per_request=0.000017, energy_efficiency=0.88),
            Node("cloud-asia-central", "cloud", 60.0, 0.0, 400, "asia-central", "online",
                 cost_per_request=0.000018, energy_efficiency=0.85),
        ]
        
        self.nodes = edge_nodes + cloud_nodes
    
    def _initialize_adaptive_policies(self):
        """Initialize adaptive load balancing policies"""
        self.adaptive_policies = {
            'RL-Agent': AdaptivePolicy('RL-Agent', 0.1, True, adaptation_threshold=0.15),
            'LeastLatency': AdaptivePolicy('LeastLatency', 0.05, False, adaptation_threshold=0.1),
            'RoundRobin': AdaptivePolicy('RoundRobin', 0.02, False, adaptation_threshold=0.05),
            'CostOptimized': AdaptivePolicy('CostOptimized', 0.08, True, adaptation_threshold=0.12),
            'QoS-Aware': AdaptivePolicy('QoS-Aware', 0.12, True, adaptation_threshold=0.18)
        }
    
    def _load_rl_models(self):
        """Load pre-trained RL models"""
        # If RL libs are unavailable, skip loading
        if DQN is None or PPO is None or A2C is None:
            self.rl_models = {}
            self.scaler = None
            # Still set feature names to avoid None usage elsewhere
            self.feature_names = [
                'edge_latency', 'cloud_latency', 'edge_load', 'cloud_load',
                'edge_congestion', 'cloud_congestion', 'request_size', 'priority',
                'edge_cost', 'cloud_cost', 'edge_energy', 'cloud_energy',
                'sla_requirement', 'service_type', 'network_utilization'
            ]
            return

        models_dir = "../trained_models"
        if os.path.exists(models_dir):
            try:
                # Load scaler
                scaler_path = "../scaler.pkl"
                if os.path.exists(scaler_path) and StandardScaler is not None:
                    with open(scaler_path, 'rb') as f:
                        try:
                            self.scaler = pickle.load(f)
                        except Exception:
                            self.scaler = None
                
                # Load models
                for model_name in ["DQN", "PPO", "A2C"]:
                    model_path = os.path.join(models_dir, f"{model_name}_model.zip")
                    if os.path.exists(model_path) and DQN is not None and PPO is not None and A2C is not None:
                        if model_name == "DQN":
                            self.rl_models[model_name] = DQN.load(model_path)
                        elif model_name == "PPO":
                            self.rl_models[model_name] = PPO.load(model_path)
                        elif model_name == "A2C":
                            self.rl_models[model_name] = A2C.load(model_path)
                        print(f"✅ Loaded {model_name} model")
                
                # Define enhanced feature names for RL state
                self.feature_names = [
                    'edge_latency', 'cloud_latency', 'edge_load', 'cloud_load',
                    'edge_congestion', 'cloud_congestion', 'request_size', 'priority',
                    'edge_cost', 'cloud_cost', 'edge_energy', 'cloud_energy',
                    'sla_requirement', 'service_type', 'network_utilization'
                ]
                
            except Exception as e:
                print(f"⚠️ Error loading RL models: {e}")
                self.rl_models = {}
    
    def _calculate_node_latency(self, node: Node, request: Request) -> float:
        """Calculate realistic latency for a node based on current conditions"""
        base_latency = node.base_latency
        
        # Add congestion effect
        congestion_factor = 1.0
        if node.role == 'edge':
            congestion_factor += self.edge_congestion * 2.0
        else:
            congestion_factor += self.cloud_congestion * 1.5
        
        # Add load effect
        load_factor = 1.0 + (node.current_load * 0.5)
        
        # Add request size effect
        size_factor = 1.0 + (request.size / 1000.0) * 0.1
        
        # Add service type effect
        service_factor = 1.0
        if request.service_type == 'compute':
            service_factor = 1.2
        elif request.service_type == 'storage':
            service_factor = 1.1
        elif request.service_type == 'network':
            service_factor = 1.3
        
        # Add random variation
        random_factor = random.uniform(0.9, 1.1)
        
        # Calculate final latency
        final_latency = base_latency * congestion_factor * load_factor * size_factor * service_factor * random_factor
        
        # Add network distance effect
        if node.role == 'edge':
            distance_latency = random.uniform(5, 15)
        else:
            distance_latency = random.uniform(20, 40)
        
        return final_latency + distance_latency
    
    def _get_rl_action(self, state: np.ndarray) -> int:
        """Get action from RL model"""
        if self.policy not in self.rl_models:
            # Fallback to heuristic
            return self._heuristic_action(state)
        
        try:
            model = self.rl_models[self.policy]
            action, _ = model.predict(state, deterministic=True)
            return int(action)
        except Exception as e:
            print(f"⚠️ RL prediction error: {e}")
            return self._heuristic_action(state)
    
    def _heuristic_action(self, state: np.ndarray) -> int:
        """Enhanced heuristic load balancing strategies"""
        edge_latency = state[0]
        cloud_latency = state[1]
        edge_load = state[2]
        cloud_load = state[3]
        edge_cost = state[8]
        cloud_cost = state[9]
        sla_requirement = state[12]
        
        if self.policy == 'LeastLatency':
            return 0 if edge_latency < cloud_latency else 1
        elif self.policy == 'RoundRobin':
            return self.total_requests % 2
        elif self.policy == 'CostOptimized':
            # Choose based on cost efficiency
            if edge_cost < cloud_cost and edge_load < 0.8:
                return 0
            else:
                return 1
        elif self.policy == 'QoS-Aware':
            # Choose based on SLA requirements
            if sla_requirement < 30 and edge_latency < sla_requirement:
                return 0
            elif cloud_latency < sla_requirement:
                return 1
            else:
                return 0 if edge_latency < cloud_latency else 1
        else:
            # Weighted round robin based on load
            if edge_load > 0.8 and cloud_load < 0.6:
                return 1  # Choose cloud
            elif cloud_load > 0.8 and edge_load < 0.6:
                return 0  # Choose edge
            else:
                return 0 if edge_latency < cloud_latency else 1
    
    def _create_state_vector(self, request: Request) -> np.ndarray:
        """Create enhanced state vector for RL agent"""
        # Get average metrics for edge and cloud nodes
        edge_nodes = [n for n in self.nodes if n.role == 'edge']
        cloud_nodes = [n for n in self.nodes if n.role == 'cloud']
        
        edge_latency = np.mean([self._calculate_node_latency(n, request) for n in edge_nodes])
        cloud_latency = np.mean([self._calculate_node_latency(n, request) for n in cloud_nodes])
        edge_load = np.mean([n.current_load for n in edge_nodes])
        cloud_load = np.mean([n.current_load for n in cloud_nodes])
        edge_cost = np.mean([n.cost_per_request for n in edge_nodes])
        cloud_cost = np.mean([n.cost_per_request for n in cloud_nodes])
        edge_energy = np.mean([n.energy_efficiency for n in edge_nodes])
        cloud_energy = np.mean([n.energy_efficiency for n in cloud_nodes])
        
        # Service type encoding
        service_type_map = {'compute': 0.0, 'storage': 0.5, 'network': 1.0}
        service_type_encoded = service_type_map.get(request.service_type, 0.0)
        
        # Network utilization (simulated)
        network_utilization = (self.edge_congestion + self.cloud_congestion) / 2.0
        
        # Normalize features
        state = np.array([
            edge_latency / 100.0,  # Normalize latency
            cloud_latency / 100.0,
            edge_load,
            cloud_load,
            self.edge_congestion,
            self.cloud_congestion,
            request.size / 1000.0,  # Normalize request size
            request.priority / 5.0,  # Normalize priority
            edge_cost * 10000,  # Scale cost
            cloud_cost * 10000,
            edge_energy,
            cloud_energy,
            request.sla_requirement / 100.0,  # Normalize SLA
            service_type_encoded,
            network_utilization
        ])
        
        return state.astype(np.float32)
    
    def _update_node_loads(self, chosen_nodes: List[Node], request: Request):
        """Update node loads and resource utilization.
        Adds small background drift to non-chosen nodes so the UI never looks static.
        """
        # Update selected path nodes based on request
        for node in chosen_nodes:
            # Simulate load increase based on request characteristics
            load_increase = random.uniform(0.01, 0.05) * (request.size / 100.0)
            node.current_load = min(1.0, node.current_load + load_increase)
            
            # Update resource utilization
            node.cpu_usage = min(1.0, node.cpu_usage + random.uniform(0.01, 0.03))
            node.memory_usage = min(1.0, node.memory_usage + random.uniform(0.005, 0.02))
            node.network_utilization = min(1.0, node.network_utilization + random.uniform(0.01, 0.04))
            
            # Simulate load decrease over time
            if random.random() < 0.1:  # 10% chance to decrease load
                node.current_load = max(0.0, node.current_load - random.uniform(0.01, 0.03))
                node.cpu_usage = max(0.0, node.cpu_usage - random.uniform(0.005, 0.02))
                node.memory_usage = max(0.0, node.memory_usage - random.uniform(0.002, 0.01))
                node.network_utilization = max(0.0, node.network_utilization - random.uniform(0.005, 0.02))

        # Apply small background drift to all other nodes so values change gradually
        chosen_set = {n.name for n in chosen_nodes}
        for node in self.nodes:
            if node.name in chosen_set:
                continue
            # Gentle decay towards baseline
            node.current_load = max(0.0, node.current_load - random.uniform(0.002, 0.01))
            node.cpu_usage = max(0.0, node.cpu_usage - random.uniform(0.001, 0.008))
            node.memory_usage = max(0.0, node.memory_usage - random.uniform(0.0005, 0.004))
            node.network_utilization = max(0.0, node.network_utilization - random.uniform(0.001, 0.008))
            # Add slight noise so UI moves even when idle
            node.current_load = min(1.0, max(0.0, node.current_load + random.uniform(-0.003, 0.003)))
            node.cpu_usage = min(1.0, max(0.0, node.cpu_usage + random.uniform(-0.003, 0.003)))
            node.memory_usage = min(1.0, max(0.0, node.memory_usage + random.uniform(-0.002, 0.002)))
            node.network_utilization = min(1.0, max(0.0, node.network_utilization + random.uniform(-0.003, 0.003)))
    
    def _update_qos_metrics(self, request: Request, chosen_latency: float, success: bool):
        """Update QoS metrics based on request processing"""
        # Update response time with exponential moving average
        alpha = 0.1  # Smoothing factor
        if self.qos_metrics.avg_response_time == 0:
            self.qos_metrics.avg_response_time = chosen_latency
        else:
            self.qos_metrics.avg_response_time = (alpha * chosen_latency + 
                                                 (1 - alpha) * self.qos_metrics.avg_response_time)
        
        # Update throughput (requests per second)
        elapsed_time = time.time() - self.start_time
        if elapsed_time > 0:
            self.qos_metrics.throughput = self.successful_requests / elapsed_time
        
        # Update error rate
        self.qos_metrics.error_rate = self.failed_requests / max(1, self.total_requests)
        
        # Update SLA compliance
        if chosen_latency > request.sla_requirement:
            self.sla_violations += 1
        self.qos_metrics.sla_compliance = 1.0 - (self.sla_violations / max(1, self.total_requests))
        
        # Update cost efficiency (requests per dollar)
        if success:
            chosen_nodes = [n for n in self.nodes if n.role == ('edge' if chosen_latency < 30 else 'cloud')]
            if chosen_nodes:
                cost = chosen_nodes[0].cost_per_request
                self.total_cost += cost
                if self.total_cost > 0:
                    self.qos_metrics.cost_efficiency = self.successful_requests / (self.total_cost * 10000)
        
        # Update energy efficiency
        if success:
            chosen_nodes = [n for n in self.nodes if n.role == ('edge' if chosen_latency < 30 else 'cloud')]
            if chosen_nodes:
                energy = chosen_nodes[0].energy_efficiency
                self.total_energy += energy
                if self.successful_requests > 0:
                    self.qos_metrics.energy_efficiency = self.total_energy / self.successful_requests
        
        # Update resource utilization (average across all nodes)
        avg_load = np.mean([n.current_load for n in self.nodes])
        avg_cpu = np.mean([n.cpu_usage for n in self.nodes])
        avg_memory = np.mean([n.memory_usage for n in self.nodes])
        avg_network = np.mean([n.network_utilization for n in self.nodes])
        self.qos_metrics.resource_utilization = (avg_load + avg_cpu + avg_memory + avg_network) / 4.0
    
    def _adapt_policy(self):
        """Adapt policy based on performance feedback"""
        if self.policy not in self.adaptive_policies:
            return
        
        policy = self.adaptive_policies[self.policy]
        if not policy.learning_enabled:
            return
        
        # Calculate recent performance
        if len(self.performance_history) >= 10:
            recent_performance = np.mean(self.performance_history[-10:])
            policy.performance_history.append(recent_performance)
            
            # Adapt if performance drops below threshold
            if len(policy.performance_history) >= 2:
                performance_change = policy.performance_history[-1] - policy.performance_history[-2]
                if performance_change < -policy.adaptation_threshold:
                    # Trigger adaptation (simplified - in real system would retrain model)
                    print(f"🔄 Adapting {self.policy} policy due to performance drop")
    
    def _generate_request(self) -> Request:
        """Generate a synthetic request with enhanced characteristics"""
        request_id = f"req_{int(time.time() * 1000)}_{random.randint(1000, 9999)}"
        service_types = ['compute', 'storage', 'network']
        
        return Request(
            id=request_id,
            timestamp=time.time(),
            size=random.randint(1, 100),  # 1-100 KB
            priority=random.randint(1, 5),
            source_region=random.choice(["us-east", "us-west", "eu-west", "asia-pacific"]),
            service_type=random.choice(service_types),
            sla_requirement=random.uniform(20, 80)  # 20-80ms SLA
        )
    
    def _simulation_loop(self):
        """Enhanced simulation loop with QoS monitoring"""
        self.start_time = time.time()
        
        while self.running:
            # Generate request
            request = self._generate_request()
            self.total_requests += 1
            
            # Create state vector
            state = self._create_state_vector(request)
            
            # Get action from RL agent or heuristic
            action = self._get_rl_action(state)
            
            # Select nodes based on action
            edge_nodes = [n for n in self.nodes if n.role == 'edge']
            cloud_nodes = [n for n in self.nodes if n.role == 'cloud']
            
            if action == 0:  # Choose edge
                chosen_nodes = edge_nodes
            else:  # Choose cloud
                chosen_nodes = cloud_nodes
            
            # Calculate latencies with realistic variation
            edge_latency = np.mean([self._calculate_node_latency(n, request) for n in edge_nodes])
            cloud_latency = np.mean([self._calculate_node_latency(n, request) for n in cloud_nodes])
            decision_latency = edge_latency if action == 0 else cloud_latency
            
            # Update node loads
            self._update_node_loads(chosen_nodes, request)
            
            # Simulate success/failure with realistic rates
            success_rate = 0.95 - (self.edge_congestion + self.cloud_congestion) * 0.1
            success = random.random() < success_rate
            
            if success:
                self.successful_requests += 1
            else:
                self.failed_requests += 1
            
            # Update QoS metrics
            self._update_qos_metrics(request, decision_latency, success)
            
            # Record performance
            performance_score = 1.0 / (decision_latency + 1) * (1.0 if success else 0.5)
            self.performance_history.append(performance_score)
            
            # Adapt policy
            self._adapt_policy()
            
            # Emit metrics
            self._emit_metrics(edge_latency, cloud_latency, decision_latency)
            
            # Control request rate
            interval = max(0.1, 1.0 / float(self.request_rate))
            time.sleep(interval)
    
    def _emit_metrics(self, edge_latency: float, cloud_latency: float, decision_latency: float):
        """Emit metrics to WebSocket clients"""
        # This will be overridden by the Flask app
        pass
    
    def start(self, rate: int, edge_c: float, cloud_c: float):
        """Start the simulation"""
        self.request_rate = max(1, rate)
        self.edge_congestion = max(0.0, min(1.0, edge_c))
        self.cloud_congestion = max(0.0, min(1.0, cloud_c))
        
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._simulation_loop, daemon=True)
            self.thread.start()
    
    def stop(self):
        """Stop the simulation"""
        self.running = False
    
    def set_policy(self, policy: str):
        """Set the load balancing policy"""
        self.policy = policy
    
    def get_status(self) -> Dict:
        """Get enhanced simulation status"""
        return {
            'running': self.running,
            'rate': self.request_rate,
            'edgeCongestion': self.edge_congestion,
            'cloudCongestion': self.cloud_congestion,
            'policy': self.policy,
            'totalRequests': self.total_requests,
            'successfulRequests': self.successful_requests,
            'failedRequests': self.failed_requests,
            'successRate': self.successful_requests / max(1, self.total_requests),
            'qosMetrics': {
                'avgResponseTime': self.qos_metrics.avg_response_time,
                'throughput': self.qos_metrics.throughput,
                'errorRate': self.qos_metrics.error_rate,
                'slaCompliance': self.qos_metrics.sla_compliance,
                'costEfficiency': self.qos_metrics.cost_efficiency,
                'energyEfficiency': self.qos_metrics.energy_efficiency,
                'resourceUtilization': self.qos_metrics.resource_utilization
            },
            'adaptivePolicies': {name: {
                'adaptationRate': policy.adaptation_rate,
                'learningEnabled': policy.learning_enabled,
                'recentPerformance': policy.performance_history[-5:] if policy.performance_history else []
            } for name, policy in self.adaptive_policies.items()}
        }
    
    def get_nodes(self) -> List[Dict]:
        """Get enhanced node status"""
        return [
            {
                'name': node.name,
                'role': node.role,
                'load': node.current_load,
                'latencyMs': self._calculate_node_latency(node, Request("dummy", time.time(), 10, 1, "us-east", "compute", 50)),
                'status': node.status,
                'capacity': node.capacity,
                'region': node.region,
                'cpuUsage': node.cpu_usage,
                'memoryUsage': node.memory_usage,
                'networkUtilization': node.network_utilization,
                'costPerRequest': node.cost_per_request,
                'energyEfficiency': node.energy_efficiency
            }
            for node in self.nodes
        ]
    
    def get_cloud_services(self) -> Dict:
        """Get cloud service integration status"""
        return self.cloud_services