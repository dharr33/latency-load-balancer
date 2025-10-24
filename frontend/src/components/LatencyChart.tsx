import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';

export type LatencyPoint = { timestamp: number; edgeMs: number; cloudMs: number; decidedMs?: number };

export default function LatencyChart({ data }: { data: LatencyPoint[] }) {
	return (
		<div className="card">
			<h3>Latency Over Time</h3>
			<div style={{ width: '100%', height: 280 }}>
				<ResponsiveContainer>
					<LineChart data={data} margin={{ top: 10, right: 20, left: 0, bottom: 0 }}>
						<CartesianGrid strokeDasharray="3 3" />
						<XAxis dataKey="timestamp" tickFormatter={(v) => new Date(v).toLocaleTimeString()} minTickGap={32} />
						<YAxis unit="ms" />
						<Tooltip labelFormatter={(v) => new Date(Number(v)).toLocaleTimeString()} />
						<Legend />
						<Line type="monotone" dataKey="edgeMs" name="Edge" stroke="#8884d8" dot={false} />
						<Line type="monotone" dataKey="cloudMs" name="Cloud" stroke="#82ca9d" dot={false} />
						<Line type="monotone" dataKey="decidedMs" name="Decision" stroke="#ff7300" dot={false} />
					</LineChart>
				</ResponsiveContainer>
			</div>
		</div>
	);
}

