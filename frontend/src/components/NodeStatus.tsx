type Node = {
	name: string;
	role: 'edge' | 'cloud';
	load: number; // 0..1
	latencyMs: number;
	status: 'online' | 'degraded' | 'offline';
};

export default function NodeStatus({ nodes }: { nodes: Node[] }) {
	return (
		<div className="card">
			<h3>Nodes</h3>
			<div className="grid">
				{nodes.map((n) => (
					<div key={n.name} className={`node ${n.status}`}>
						<div className="node-header">
							<strong>{n.name}</strong>
							<span className={`role ${n.role}`}>{n.role}</span>
						</div>
						<div className="node-body">
							<div>Latency: {n.latencyMs.toFixed(1)} ms</div>
							<div>Load: {(n.load * 100).toFixed(0)}%</div>
							<div>Status: {n.status}</div>
							<div className="progress"><span style={{ width: `${Math.min(100, Math.max(0, n.load * 100))}%` }} /></div>
						</div>
					</div>
				))}
			</div>
		</div>
	);
}

