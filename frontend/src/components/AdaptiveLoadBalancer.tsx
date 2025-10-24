import React from 'react';

interface AdaptivePolicy {
	adaptationRate: number;
	learningEnabled: boolean;
	recentPerformance: number[];
}

interface AdaptiveLoadBalancerProps {
	adaptivePolicies: Record<string, AdaptivePolicy>;
	performanceHistory: number[];
}

export default function AdaptiveLoadBalancer({ adaptivePolicies, performanceHistory }: AdaptiveLoadBalancerProps) {
	const getPolicyColor = (policyName: string) => {
		const colors = {
			'RL-Agent': '#3b82f6',
			'LeastLatency': '#10b981',
			'RoundRobin': '#f59e0b',
			'CostOptimized': '#8b5cf6',
			'QoS-Aware': '#ef4444'
		};
		return colors[policyName as keyof typeof colors] || '#6b7280';
	};

	const getPerformanceTrend = (values: number[]) => {
		if (values.length < 2) return 'stable';
		const recent = values.slice(-3);
		const avg = recent.reduce((a, b) => a + b, 0) / recent.length;
		const prev = values.slice(-6, -3).reduce((a, b) => a + b, 0) / 3;
		if (avg > prev * 1.05) return 'improving';
		if (avg < prev * 0.95) return 'declining';
		return 'stable';
	};

	return (
		<div className="adaptive-load-balancer">
			<h2>Adaptive Load Balancing Policies</h2>
			
			<div className="policies-overview">
				{Object.entries(adaptivePolicies).map(([name, policy]) => (
					<div key={name} className="policy-card">
						<div className="policy-header">
							<h3 style={{ color: getPolicyColor(name) }}>{name}</h3>
							<div className="policy-status">
								<span className={`learning ${policy.learningEnabled ? 'enabled' : 'disabled'}`}>
									{policy.learningEnabled ? 'Learning' : 'Static'}
								</span>
							</div>
						</div>
						
						<div className="policy-metrics">
							<div className="metric">
								<label>Adaptation Rate</label>
								<div className="progress-bar">
									<div 
										className="progress-fill" 
										style={{ 
											width: `${policy.adaptationRate * 100}%`,
											backgroundColor: getPolicyColor(name)
										}}
									/>
								</div>
								<span>{(policy.adaptationRate * 100).toFixed(1)}%</span>
							</div>
							
							{policy.recentPerformance.length > 0 && (
								<div className="metric">
									<label>Recent Performance</label>
									<div className="performance-trend">
										<span className={`trend ${getPerformanceTrend(policy.recentPerformance)}`}>
											{getPerformanceTrend(policy.recentPerformance)}
										</span>
										<span className="avg-performance">
											{(policy.recentPerformance.reduce((a, b) => a + b, 0) / policy.recentPerformance.length).toFixed(3)}
										</span>
									</div>
								</div>
							)}
						</div>
					</div>
				))}
			</div>

			<div className="performance-history">
				<h3>Performance History</h3>
				<div className="chart-container">
					<svg width="100%" height="200" viewBox="0 0 400 200">
						{performanceHistory.map((value, index) => {
							const x = (index / (performanceHistory.length - 1)) * 400;
							const y = 200 - (value * 200);
							return (
								<circle
									key={index}
									cx={x}
									cy={y}
									r="2"
									fill="#3b82f6"
									opacity={0.7}
								/>
							);
						})}
						{performanceHistory.map((value, index) => {
							if (index === 0) return null;
							const x1 = ((index - 1) / (performanceHistory.length - 1)) * 400;
							const y1 = 200 - (performanceHistory[index - 1] * 200);
							const x2 = (index / (performanceHistory.length - 1)) * 400;
							const y2 = 200 - (value * 200);
							return (
								<line
									key={`line-${index}`}
									x1={x1}
									y1={y1}
									x2={x2}
									y2={y2}
									stroke="#3b82f6"
									strokeWidth="1"
									opacity={0.5}
								/>
							);
						})}
					</svg>
				</div>
			</div>

			<div className="adaptation-insights">
				<h3>Adaptation Insights</h3>
				<div className="insights-grid">
					<div className="insight-card">
						<h4>Learning Policies</h4>
						<p>
							{Object.values(adaptivePolicies).filter(p => p.learningEnabled).length} out of {Object.keys(adaptivePolicies).length} policies are actively learning and adapting to changing conditions.
						</p>
					</div>
					<div className="insight-card">
						<h4>Performance Stability</h4>
						<p>
							{performanceHistory.length > 0 ? 
								`Current performance score: ${performanceHistory[performanceHistory.length - 1].toFixed(3)}` :
								'No performance data available'
							}
						</p>
					</div>
					<div className="insight-card">
						<h4>Adaptation Activity</h4>
						<p>
							{Object.values(adaptivePolicies).reduce((sum, p) => sum + p.adaptationRate, 0).toFixed(2)} total adaptation rate across all policies.
						</p>
					</div>
				</div>
			</div>
		</div>
	);
}