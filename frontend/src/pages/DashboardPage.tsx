import LatencyChart, { LatencyPoint } from '../components/LatencyChart';
import NodeStatus from '../components/NodeStatus';
import QoSDashboard from '../components/QoSDashboard';
import AdaptiveLoadBalancer from '../components/AdaptiveLoadBalancer';
import { useEffect, useMemo, useRef, useState } from 'react';
import { startSimulation, stopSimulation, getStatus } from '../services/apiClient';
import useLiveMetrics from '../state/useLiveMetrics';

export default function DashboardPage() {
	const { 
		metrics, 
		nodes, 
		qosMetrics, 
		adaptivePolicies, 
		cloudServices, 
    start, 
    stop 
	} = useLiveMetrics();
    const mockMode = true; // hardcode random demo mode
    const [simRunning, setSimRunning] = useState<boolean>(false);
    const [mockMetrics, setMockMetrics] = useState<LatencyPoint[]>([]);
    const [mockNodes, setMockNodes] = useState<any[]>([]);
    const [mockQos, setMockQos] = useState({
        avgResponseTime: 0,
        throughput: 0,
        errorRate: 0,
        slaCompliance: 0.97,
        costEfficiency: 0.45,
        energyEfficiency: 0.82,
        resourceUtilization: 0.38
    });
    const mockTimer = useRef<any>(null);

    useEffect(() => {
        if (mockMode) {
            // Initialize mock nodes
            setMockNodes([
                { name: 'edge-us-east', role: 'edge', load: 0.25, latencyMs: 22, status: 'online', cpuUsage: 0.32, memoryUsage: 0.28, networkUtilization: 0.22, costPerRequest: 0.000025, energyEfficiency: 0.8 },
                { name: 'edge-eu-west', role: 'edge', load: 0.20, latencyMs: 26, status: 'online', cpuUsage: 0.27, memoryUsage: 0.24, networkUtilization: 0.20, costPerRequest: 0.000024, energyEfficiency: 0.82 },
                { name: 'cloud-us-central', role: 'cloud', load: 0.45, latencyMs: 70, status: 'online', cpuUsage: 0.40, memoryUsage: 0.35, networkUtilization: 0.30, costPerRequest: 0.000016, energyEfficiency: 0.9 },
                { name: 'cloud-eu-central', role: 'cloud', load: 0.42, latencyMs: 80, status: 'online', cpuUsage: 0.38, memoryUsage: 0.34, networkUtilization: 0.28, costPerRequest: 0.000017, energyEfficiency: 0.88 }
            ]);
            // Seed metrics
            const t = Date.now();
            const seed: LatencyPoint[] = Array.from({ length: 60 }).map((_, i) => {
                const ts = t - (60 - i) * 1000;
                const edge = 18 + Math.random() * 15;
                const cloud = 55 + Math.random() * 45;
                const decided = Math.random() < 0.6 ? edge : cloud;
                return { timestamp: ts, edgeMs: edge, cloudMs: cloud, decidedMs: decided };
            });
            setMockMetrics(seed);
            mockTimer.current = setInterval(() => {
                setMockMetrics(prev => {
                    const edge = 18 + Math.random() * 15;
                    const cloud = 55 + Math.random() * 45;
                    const decided = Math.random() < 0.6 ? edge : cloud;
                    const next = [...prev, { timestamp: Date.now(), edgeMs: edge, cloudMs: cloud, decidedMs: decided }];
                    return next.slice(-300);
                });
                setMockNodes(prev => prev.map(n => {
                    const jitter = (min: number, max: number) => (Math.random() * (max - min) + min);
                    const load = Math.min(1, Math.max(0, n.load + jitter(-0.02, 0.03)));
                    const cpu = Math.min(1, Math.max(0, n.cpuUsage + jitter(-0.015, 0.02)));
                    const mem = Math.min(1, Math.max(0, n.memoryUsage + jitter(-0.01, 0.015)));
                    const net = Math.min(1, Math.max(0, n.networkUtilization + jitter(-0.015, 0.02)));
                    const baseLatency = n.role === 'edge' ? 18 : 55;
                    const extra = n.role === 'edge' ? 15 : 45;
                    const latencyMs = baseLatency + Math.random() * extra + load * 10;
                    return { ...n, load, cpuUsage: cpu, memoryUsage: mem, networkUtilization: net, latencyMs };
                }));
                setMockQos(prev => ({
                    avgResponseTime: Math.max(18, Math.min(95, prev.avgResponseTime * 0.9 + (15 + Math.random() * 80) * 0.1)),
                    throughput: Math.max(2, Math.min(50, prev.throughput * 0.85 + (10 + Math.random() * 20) * 0.15)),
                    errorRate: Math.max(0, Math.min(0.15, prev.errorRate * 0.9 + (Math.random() * 0.03))),
                    slaCompliance: Math.max(0.85, Math.min(0.999, prev.slaCompliance * 0.9 + (0.9 + Math.random() * 0.09) * 0.1)),
                    costEfficiency: Math.max(0.2, Math.min(0.8, prev.costEfficiency * 0.9 + (0.3 + Math.random() * 0.4) * 0.1)),
                    energyEfficiency: Math.max(0.6, Math.min(0.95, prev.energyEfficiency * 0.9 + (0.75 + Math.random() * 0.2) * 0.1)),
                    resourceUtilization: Math.max(0.2, Math.min(0.9, prev.resourceUtilization * 0.9 + (0.3 + Math.random() * 0.5) * 0.1))
                }));
            }, 1000);
            return () => clearInterval(mockTimer.current);
        }
        // Non-mock mode (kept for future): connect to backend
        if (typeof window !== 'undefined' && !localStorage.getItem('apiBaseUrl')) {
            localStorage.setItem('apiBaseUrl', 'http://localhost:5000');
        }
        start();
        getStatus().then(s => setSimRunning(Boolean(s?.running))).catch(() => {});
        return () => stop();
    }, [start, stop, mockMode]);

    async function onStart() {
        try {
            const res = await startSimulation({ rate: 50, edgeCongestion: 0.2, cloudCongestion: 0.1 });
            setSimRunning(Boolean(res?.running));
        } catch {}
    }

    async function onStop() {
        try {
            const res = await stopSimulation();
            setSimRunning(Boolean(res?.running));
        } catch {}
    }

    const chartData: LatencyPoint[] = useMemo(() => {
        if (mockMode) return mockMetrics;
        return metrics.map(m => ({
            timestamp: m.timestamp,
            edgeMs: m.edgeLatencyMs,
            cloudMs: m.cloudLatencyMs,
            decidedMs: m.decisionLatencyMs
        }));
    }, [metrics, mockMetrics, mockMode]);

	// Generate performance history from metrics for adaptive visualization
	const performanceHistory = useMemo(() => {
		return metrics.map(m => {
			// Calculate performance score based on decision latency
			const latencyScore = 1.0 / (m.decisionLatencyMs + 1);
			return latencyScore;
		}).slice(-50); // Keep last 50 data points
	}, [metrics]);


	return (
		<div className="dashboard-page">
			<div className="dashboard-header">
				<h1>Latency-Aware Load Balancer Dashboard</h1>
				<p>Real-time monitoring of cloud-edge resource utilization and adaptive load balancing</p>
			</div>

            <div className="main-metrics">
                <div className="grid-2">
                    <LatencyChart data={chartData} />
                    <NodeStatus nodes={mockMode ? mockNodes : nodes} />
                </div>
            </div>

            <div className="enhanced-metrics">
                <QoSDashboard qosMetrics={mockMode ? mockQos : qosMetrics} nodes={mockMode ? mockNodes : nodes} />
            </div>

			<div className="adaptive-section">
				<AdaptiveLoadBalancer 
					adaptivePolicies={adaptivePolicies} 
					performanceHistory={performanceHistory} 
				/>
			</div>

			
		</div>
	);
}

