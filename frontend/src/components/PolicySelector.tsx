type Props = {
	selected: string;
	policies: string[];
	onChange: (p: string) => void;
};

export default function PolicySelector({ selected, policies, onChange }: Props) {
	return (
		<div className="card">
			<h3>Policy</h3>
			<div className="row">
				<select value={selected} onChange={(e) => onChange(e.target.value)}>
					{policies.map((p) => (
						<option key={p} value={p}>{p}</option>
					))}
				</select>
				<button onClick={() => onChange(selected)}>Apply</button>
			</div>
		</div>
	);
}

