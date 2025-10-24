import { useEffect, useState } from 'react';
import api from '../services/apiClient';

export default function SimulatorPage() {
	const [rate, setRate] = useState<number>(50);
	const [edgeCongestion, setEdgeCongestion] = useState<number>(0.2);
	const [cloudCongestion, setCloudCongestion] = useState<number>(0.1);
	const [running, setRunning] = useState<boolean>(false);
	const [message, setMessage] = useState<string>('');

	useEffect(() => {
		api.get('/sim/status').then(r => setRunning(Boolean(r.data?.running))).catch(() => {});
	}, []);

	async function startSim() {
		setMessage('');
		try {
			await api.post('/sim/start', { rate, edgeCongestion, cloudCongestion });
			setRunning(true);
			setMessage('Simulation started');
		} catch {
			setMessage('Failed to start simulation');
		}
	}

	async function stopSim() {
		setMessage('');
		try {
			await api.post('/sim/stop');
			setRunning(false);
			setMessage('Simulation stopped');
		} catch {
			setMessage('Failed to stop simulation');
		}
	}

	return (
		<div className="card">
			<h3>Traffic & Congestion Simulator</h3>
			<div className="stack">
				<label>Request rate (req/s)
					<input type="number" value={rate} onChange={(e) => setRate(Number(e.target.value))} min={1} max={1000} />
				</label>
				<label>Edge congestion (0..1)
					<input type="number" value={edgeCongestion} onChange={(e) => setEdgeCongestion(Number(e.target.value))} min={0} max={1} step={0.05} />
				</label>
				<label>Cloud congestion (0..1)
					<input type="number" value={cloudCongestion} onChange={(e) => setCloudCongestion(Number(e.target.value))} min={0} max={1} step={0.05} />
				</label>
				<div className="row">
					<button onClick={startSim} disabled={running}>Start</button>
					<button onClick={stopSim} disabled={!running} className="secondary">Stop</button>
				</div>
				{message && <span>{message}</span>}
			</div>
		</div>
	);
}

