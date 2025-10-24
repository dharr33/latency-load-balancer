import api from '../services/apiClient';
import { useState } from 'react';

export default function SettingsPage() {
	const [baseUrl, setBaseUrl] = useState<string>(localStorage.getItem('apiBaseUrl') || import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000');
	const [message, setMessage] = useState<string>('');

	function save() {
		localStorage.setItem('apiBaseUrl', baseUrl);
		setMessage('Saved. Refresh to apply.');
	}

	async function ping() {
		setMessage('');
		try {
			await api.get('/health');
			setMessage('Backend reachable');
		} catch {
			setMessage('Backend not reachable');
		}
	}

	return (
		<div className="card">
			<h3>Settings</h3>
			<label>API Base URL
				<input value={baseUrl} onChange={(e) => setBaseUrl(e.target.value)} />
			</label>
			<div className="row">
				<button onClick={save}>Save</button>
				<button className="secondary" onClick={ping}>Ping</button>
			</div>
			{message && <span>{message}</span>}
		</div>
	);
}

