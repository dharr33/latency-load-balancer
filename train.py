import os
import numpy as np
import pandas as pd
from stable_baselines3 import DQN, PPO, A2C
from stable_baselines3.common.vec_env import DummyVecEnv, VecMonitor
from dataset_utils import load_and_preprocess_local
from latency_env import LatencyEnv

# ----------------------
# Config
# ----------------------
DATA_FILE = "embed_api_latency.csv"
SAVE_DIR = "trained_models"
os.makedirs(SAVE_DIR, exist_ok=True)

TIMESTEPS = 100_000   # increase for better learning

# ----------------------
# Load dataset
# ----------------------
raw_df, features, enc, scaler = load_and_preprocess_local(DATA_FILE)
features = np.nan_to_num(features, nan=0.0, posinf=1.0, neginf=-1.0)

# ----------------------
# Training helper
# ----------------------
def train_and_save(model_class, model_name):
    print(f"\n🚀 Training {model_name}...")

    # Environment (wrap with VecEnv for SB3)
    def make_env():
        return LatencyEnv(features, raw_df)

    env = DummyVecEnv([make_env])
    env = VecMonitor(env)

    # Instantiate model
    if model_name == "DQN":
        model = model_class("MlpPolicy", env, verbose=1, buffer_size=50_000, learning_rate=1e-3)
    else:
        model = model_class("MlpPolicy", env, verbose=1, learning_rate=1e-3)

    # Train
    model.learn(total_timesteps=TIMESTEPS)

    # Save
    save_path = os.path.join(SAVE_DIR, f"{model_name}_model")
    model.save(save_path)
    print(f"✅ {model_name} saved to {save_path}")


# ----------------------
# Train all models
# ----------------------
if __name__ == "__main__":
    train_and_save(DQN, "DQN")
    train_and_save(PPO, "PPO")
    train_and_save(A2C, "A2C")
    print("\n🎉 Training complete for all models!")

