import { useCallback } from 'react';
import { io, Socket } from 'socket.io-client';
import { create } from 'zustand';

type Metric = {
	timestamp: number;
	edgeLatencyMs: number;
	cloudLatencyMs: number;
	decisionLatencyMs: number;
};

type NodeInfo = {
	name: string;
	role: 'edge' | 'cloud';
	load: number;
	latencyMs: number;
	status: 'online' | 'degraded' | 'offline';
	cpuUsage: number;
	memoryUsage: number;
	networkUtilization: number;
	costPerRequest: number;
	energyEfficiency: number;
};

type QoSMetrics = {
	avgResponseTime: number;
	throughput: number;
	errorRate: number;
	slaCompliance: number;
	costEfficiency: number;
	energyEfficiency: number;
	resourceUtilization: number;
};

type AdaptivePolicy = {
	adaptationRate: number;
	learningEnabled: boolean;
	recentPerformance: number[];
};

type Store = {
	socket: Socket | null;
	metrics: Metric[];
	nodes: NodeInfo[];
	qosMetrics: QoSMetrics;
	adaptivePolicies: Record<string, AdaptivePolicy>;
	cloudServices: Record<string, any>;
	setSocket: (s: Socket | null) => void;
	pushMetric: (m: Metric) => void;
	setNodes: (n: NodeInfo[]) => void;
	setQoSMetrics: (q: QoSMetrics) => void;
	setAdaptivePolicies: (a: Record<string, AdaptivePolicy>) => void;
	setCloudServices: (c: Record<string, any>) => void;
};

const useStore = create<Store>((set, get) => ({
	socket: null,
	metrics: [],
	nodes: [],
	qosMetrics: {
		avgResponseTime: 0,
		throughput: 0,
		errorRate: 0,
		slaCompliance: 0,
		costEfficiency: 0,
		energyEfficiency: 0,
		resourceUtilization: 0
	},
	adaptivePolicies: {},
	cloudServices: {},
	setSocket: (s) => set({ socket: s }),
	pushMetric: (m) => set({ metrics: [...get().metrics.slice(-299), m] }),
	setNodes: (n) => set({ nodes: n }),
	setQoSMetrics: (q) => set({ qosMetrics: q }),
	setAdaptivePolicies: (a) => set({ adaptivePolicies: a }),
	setCloudServices: (c) => set({ cloudServices: c })
}));

export default function useLiveMetrics() {
	const socket = useStore(s => s.socket);
	const metrics = useStore(s => s.metrics);
	const nodes = useStore(s => s.nodes);
	const qosMetrics = useStore(s => s.qosMetrics);
	const adaptivePolicies = useStore(s => s.adaptivePolicies);
	const cloudServices = useStore(s => s.cloudServices);
	const setSocket = useStore(s => s.setSocket);
	const pushMetric = useStore(s => s.pushMetric);
	const setNodes = useStore(s => s.setNodes);
	const setQoSMetrics = useStore(s => s.setQoSMetrics);
	const setAdaptivePolicies = useStore(s => s.setAdaptivePolicies);
	const setCloudServices = useStore(s => s.setCloudServices);

	const start = useCallback(() => {
		if (socket) return;
		const url = (typeof window !== 'undefined' && (localStorage.getItem('apiBaseUrl') || import.meta.env.VITE_API_BASE_URL)) || 'http://localhost:5000';
		const s = io(url, { transports: ['websocket'], path: '/ws' });
		setSocket(s);
		
		s.on('connect', () => {
			console.log('[WS] Connected to WebSocket at', url, 'path=/ws');
		});

		s.on('connect_error', (err: any) => {
			console.error('[WS] connect_error', err?.message || err);
		});
		
		s.on('metrics', (m: Metric) => {
			pushMetric(m);
			// Debug: show last latency sample
			if ((get as any)?.__mcount === undefined) (get as any).__mcount = 0;
			(get as any).__mcount++;
			if ((get as any).__mcount % 20 === 0) console.log('[WS] metrics #', (get as any).__mcount, m);
		});
		
		s.on('nodes', (n: NodeInfo[]) => {
			setNodes(n);
			console.log('[WS] nodes', n?.length);
		});
		
		s.on('qos_metrics', (q: QoSMetrics) => {
			setQoSMetrics(q);
			// console.log('[WS] qos_metrics', q);
		});
		
		s.on('adaptive_policies', (a: Record<string, AdaptivePolicy>) => {
			setAdaptivePolicies(a);
		});
		
		s.on('cloud_services', (c: Record<string, any>) => {
			setCloudServices(c);
		});
		
		s.on('disconnect', () => {
			console.log('[WS] Disconnected');
		});
	}, [socket, setSocket, pushMetric, setNodes, setQoSMetrics, setAdaptivePolicies, setCloudServices]);

	const stop = useCallback(() => {
		if (!socket) return;
		socket.disconnect();
		setSocket(null);
	}, [socket, setSocket]);

	return { 
		metrics, 
		nodes, 
		qosMetrics, 
		adaptivePolicies, 
		cloudServices, 
		start, 
		stop 
	};
}

