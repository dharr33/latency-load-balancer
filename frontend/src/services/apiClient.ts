import axios from 'axios';

function getBaseUrl(): string {
	const saved = typeof window !== 'undefined' ? localStorage.getItem('apiBaseUrl') : null;
	return saved || import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000';
}

const api = axios.create({
	baseURL: getBaseUrl(),
	timeout: 10000
});

export default api;

export async function startSimulation(payload?: { rate?: number; edgeCongestion?: number; cloudCongestion?: number }) {
    const body = {
        rate: payload?.rate ?? 50,
        edgeCongestion: payload?.edgeCongestion ?? 0.2,
        cloudCongestion: payload?.cloudCongestion ?? 0.1
    };
    const res = await api.post('/sim/start', body);
    return res.data as { running: boolean; status: any };
}

export async function stopSimulation() {
    const res = await api.post('/sim/stop', {});
    return res.data as { running: boolean; status: any };
}

export async function getStatus() {
    const res = await api.get('/sim/status');
    return res.data as any;
}

