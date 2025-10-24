from stable_baselines3 import DQN
from dataset_utils import load_and_preprocess_local
from latency_env import LatencyEnv
import numpy as np
import joblib

# Load preprocessors
enc = joblib.load("encoder.pkl")
scaler = joblib.load("scaler.pkl")

# Load dataset again to match training setup
raw_df, features, _, _ = load_and_preprocess_local("embed_api_latency.csv")

# Create environment
env = LatencyEnv(features, raw_df)

# Load model
model = DQN.load("latency_rl_model")

# Test model
episodes = 5
total_rewards = []
for ep in range(episodes):
    obs, _ = env.reset()
    done = False
    ep_reward = 0
    while not done:
        action, _ = model.predict(obs, deterministic=True)
        obs, reward, done, _, _ = env.step(action)
        ep_reward += reward
    total_rewards.append(ep_reward)
    print(f"Episode {ep+1} Reward: {ep_reward}")

print(f"📊 Average reward: {np.mean(total_rewards):.2f}")
