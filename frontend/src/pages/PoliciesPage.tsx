import { useEffect, useState } from 'react';
import PolicySelector from '../components/PolicySelector';
import api from '../services/apiClient';

export default function PoliciesPage() {
	const [policies, setPolicies] = useState<string[]>(['RoundRobin', 'LeastLatency', 'RL-Agent']);
	const [selected, setSelected] = useState<string>('RL-Agent');
	const [saving, setSaving] = useState(false);
	const [message, setMessage] = useState<string>('');

	useEffect(() => {
		// Optionally fetch from backend
		api.get<string[]>('/policies').then(r => setPolicies(r.data)).catch(() => {});
		api.get<{ active: string }>('/policy').then(r => setSelected(r.data.active)).catch(() => {});
	}, []);

	async function applyPolicy(p: string) {
		setSaving(true);
		setMessage('');
		try {
			await api.post('/policy', { policy: p });
			setMessage('Policy applied');
		} catch (e) {
			setMessage('Failed to apply policy');
		} finally {
			setSaving(false);
		}
	}

	return (
		<div className="stack">
			<PolicySelector selected={selected} policies={policies} onChange={(p) => { setSelected(p); applyPolicy(p); }} />
			{saving && <span>Saving...</span>}
			{message && <span>{message}</span>}
		</div>
	);
}

