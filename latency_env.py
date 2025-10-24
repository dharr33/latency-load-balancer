import gymnasium as gym
from gymnasium import spaces
import numpy as np

class LatencyEnv(gym.Env):
    def __init__(self, features, df):
        super().__init__()
        self.features = features
        self.df = df.fillna({"latency": 999999})
        self.n_providers = df["provider_id"].nunique()
        self.current_idx = 0

        # Action = choose a provider
        self.action_space = spaces.Discrete(self.n_providers)

        # Observations = feature vector for this timestep
        self.observation_space = spaces.Box(
            low=0.0, high=1.0, shape=(features.shape[1],), dtype=np.float32
        )

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.current_idx = 0

        # Shuffle dataset each episode for stochasticity
        self.df = self.df.sample(frac=1).reset_index(drop=True)

        return self.features[self.current_idx], {}

    def step(self, action):
        row = self.df.iloc[self.current_idx]

        # Add stochastic noise (±10%) to latency/load/congestion
        latency_val = row["latency"]
        if isinstance(latency_val, (list, np.ndarray)):
            chosen_latency = latency_val[action] * np.random.uniform(0.9, 1.1)
        else:
            chosen_latency = latency_val * np.random.uniform(0.9, 1.1)

        chosen_load = row.get("load", 1) * np.random.uniform(0.95, 1.05)
        chosen_congestion = row.get("congestion", 1) * np.random.uniform(0.95, 1.05)

        # Base reward
        reward = 1 / (chosen_latency + 1)
        reward *= 1 / (chosen_load + 1)
        reward *= 1 / (chosen_congestion + 1)

        # Find the best provider (minimum latency)
        if isinstance(latency_val, (list, np.ndarray)):
            best_provider = np.argmin(latency_val)
        else:
            best_provider = row["provider_id"]

        # Bonus for best choice, penalty for wrong choice
        if action == best_provider:
            reward += 0.5
        else:
            reward -= 0.2

        # Next state
        self.current_idx += 1
        done = self.current_idx >= len(self.df)
        obs = self.features[self.current_idx] if not done else np.zeros_like(self.features[0])

        return obs, reward, done, False, {}

