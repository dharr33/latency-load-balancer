import { NavLink } from 'react-router-dom';

export default function Header() {
	return (
		<header className="header">
			<h1 className="brand">Latency LB</h1>
			<nav className="nav">
				<NavLink to="/dashboard" className={({ isActive }) => isActive ? 'active' : ''}>Dashboard</NavLink>
				<NavLink to="/policies" className={({ isActive }) => isActive ? 'active' : ''}>Policies</NavLink>
				<NavLink to="/simulator" className={({ isActive }) => isActive ? 'active' : ''}>Simulator</NavLink>
				<NavLink to="/settings" className={({ isActive }) => isActive ? 'active' : ''}>Settings</NavLink>
			</nav>
		</header>
	);
}

