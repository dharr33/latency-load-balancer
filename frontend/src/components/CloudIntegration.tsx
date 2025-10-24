import React from 'react';

interface CloudService {
	latency: number;
	cost: number;
	scalability: number;
}

interface CloudIntegrationProps {
	cloudServices: Record<string, CloudService>;
}

export default function CloudIntegration({ cloudServices }: CloudIntegrationProps) {
	const getServiceIcon = (serviceName: string) => {
		const icons = {
			'aws_lambda': '⚡',
			'azure_functions': '☁️',
			'gcp_cloud_functions': '🌐',
			'edge_compute': '📡'
		};
		return icons[serviceName as keyof typeof icons] || '🔧';
	};

	const getServiceName = (serviceName: string) => {
		const names = {
			'aws_lambda': 'AWS Lambda',
			'azure_functions': 'Azure Functions',
			'gcp_cloud_functions': 'GCP Cloud Functions',
			'edge_compute': 'Edge Compute'
		};
		return names[serviceName as keyof typeof names] || serviceName;
	};

	const getLatencyColor = (latency: number) => {
		if (latency < 30) return '#10b981'; // green
		if (latency < 50) return '#f59e0b'; // yellow
		return '#ef4444'; // red
	};

	const getCostColor = (cost: number) => {
		if (cost < 0.00002) return '#10b981'; // green
		if (cost < 0.00003) return '#f59e0b'; // yellow
		return '#ef4444'; // red
	};

	const getScalabilityColor = (scalability: number) => {
		if (scalability > 0.85) return '#10b981'; // green
		if (scalability > 0.7) return '#f59e0b'; // yellow
		return '#ef4444'; // red
	};

	return (
		<div className="cloud-integration">
			<h2>Cloud Service Integration</h2>
			
			<div className="services-overview">
				{Object.entries(cloudServices).map(([serviceName, service]) => (
					<div key={serviceName} className="service-card">
						<div className="service-header">
							<span className="service-icon">{getServiceIcon(serviceName)}</span>
							<h3>{getServiceName(serviceName)}</h3>
						</div>
						
						<div className="service-metrics">
							<div className="metric">
								<label>Latency</label>
								<div className="metric-value" style={{ color: getLatencyColor(service.latency) }}>
									{service.latency}ms
								</div>
							</div>
							
							<div className="metric">
								<label>Cost per Request</label>
								<div className="metric-value" style={{ color: getCostColor(service.cost) }}>
									${service.cost.toFixed(6)}
								</div>
							</div>
							
							<div className="metric">
								<label>Scalability</label>
								<div className="metric-value" style={{ color: getScalabilityColor(service.scalability) }}>
									{(service.scalability * 100).toFixed(0)}%
								</div>
							</div>
						</div>
						
						<div className="service-status">
							<div className="status-indicator">
								<div className="status-dot online"></div>
								<span>Active</span>
							</div>
						</div>
					</div>
				))}
			</div>

			<div className="integration-summary">
				<h3>Integration Summary</h3>
				<div className="summary-grid">
					<div className="summary-card">
						<h4>Total Services</h4>
						<div className="summary-value">{Object.keys(cloudServices).length}</div>
						<p>Active cloud and edge services</p>
					</div>
					
					<div className="summary-card">
						<h4>Average Latency</h4>
						<div className="summary-value">
							{(Object.values(cloudServices).reduce((sum, s) => sum + s.latency, 0) / Object.keys(cloudServices).length).toFixed(1)}ms
						</div>
						<p>Across all services</p>
					</div>
					
					<div className="summary-card">
						<h4>Cost Efficiency</h4>
						<div className="summary-value">
							${(Object.values(cloudServices).reduce((sum, s) => sum + s.cost, 0) / Object.keys(cloudServices).length).toFixed(6)}
						</div>
						<p>Average cost per request</p>
					</div>
					
					<div className="summary-card">
						<h4>Scalability Score</h4>
						<div className="summary-value">
							{(Object.values(cloudServices).reduce((sum, s) => sum + s.scalability, 0) / Object.keys(cloudServices).length * 100).toFixed(0)}%
						</div>
						<p>Overall scalability</p>
					</div>
				</div>
			</div>

			<div className="integration-benefits">
				<h3>Integration Benefits</h3>
				<div className="benefits-list">
					<div className="benefit-item">
						<span className="benefit-icon">🚀</span>
						<div>
							<h4>Dynamic Scaling</h4>
							<p>Automatically scale resources based on demand patterns and load balancing decisions.</p>
						</div>
					</div>
					
					<div className="benefit-item">
						<span className="benefit-icon">💰</span>
						<div>
							<h4>Cost Optimization</h4>
							<p>Intelligently route requests to minimize costs while maintaining performance.</p>
						</div>
					</div>
					
					<div className="benefit-item">
						<span className="benefit-icon">⚡</span>
						<div>
							<h4>Latency Reduction</h4>
							<p>Leverage edge computing to reduce latency for time-sensitive applications.</p>
						</div>
					</div>
					
					<div className="benefit-item">
						<span className="benefit-icon">🔄</span>
						<div>
							<h4>Adaptive Load Balancing</h4>
							<p>Continuously adapt load balancing strategies based on real-time performance metrics.</p>
						</div>
					</div>
				</div>
			</div>
		</div>
	);
}