import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from dataset_utils import load_and_preprocess_local
from latency_env import LatencyEnv
from stable_baselines3 import DQN, PPO, A2C
from stable_baselines3.common.vec_env import DummyVecEnv, VecMonitor
import os

# ----------------------
# Configuration
# ----------------------
MODEL_PATHS = {
    "DQN": "latency_dqn_model",
    "PPO": "latency_ppo_model",
    "A2C": "latency_a2c_model"
}

N_EPISODES = 5
OUTPUT_DIR = "evaluation_results"
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ----------------------
# Load dataset & preprocessors
# ----------------------
raw_df, features, enc, scaler = load_and_preprocess_local("embed_api_latency.csv")
features = np.nan_to_num(features, nan=0.0, posinf=1.0, neginf=-1.0)

# ----------------------
# Helper function to evaluate a model
# ----------------------
def evaluate_model(model_class, model_path, features, raw_df):
    print(f"\nEvaluating {model_class.__name__}...")

    # ✅ Correct way: create LatencyEnv first, then wrap
    base_env = LatencyEnv(features, raw_df)
    env = DummyVecEnv([lambda: base_env])
    env = VecMonitor(env)

    # Load model
    model = model_class.load(model_path, env=env)
    print("✅ Model loaded successfully!")

    all_rewards = []
    optimal_choices = 0
    total_steps = 0
    action_counts = {}

    for ep in range(N_EPISODES):
        obs = env.reset()  # VecEnv returns obs only
        done = False
        ep_reward = 0
        step_idx = 0

        while not done:
            action, _ = model.predict(obs, deterministic=True)
            action = int(action[0])  # unwrap action

            # Step the environment
            obs, reward, done_array, info = env.step([action])
            done = done_array[0]

            # Reward may be array
            reward_val = float(reward[0])
            ep_reward += reward_val

            # Track optimal choices
            if step_idx < len(raw_df) and action == raw_df.iloc[step_idx]["provider_id"]:
                optimal_choices += 1

            # Track action distribution
            action_counts[action] = action_counts.get(action, 0) + 1
            total_steps += 1
            step_idx += 1

        all_rewards.append(ep_reward)

    # Metrics
    avg_reward = np.mean(all_rewards)
    optimal_rate = (optimal_choices / total_steps) * 100 if total_steps > 0 else 0

    # Print metrics
    print(f"📊 Average reward: {avg_reward:.2f}")
    print(f"🎯 Optimal choice rate: {optimal_rate:.2f}%")
    print("⚖️ Action distribution (top 10):")
    for act, count in sorted(action_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"  action={act} count={count}")

    # ----------------------
    # Save metrics to CSV
    # ----------------------
    metrics_df = pd.DataFrame({
        "episode": np.arange(1, N_EPISODES+1),
        "reward": all_rewards
    })
    metrics_df.to_csv(os.path.join(OUTPUT_DIR, f"{model_class.__name__}_metrics.csv"), index=False)

    # Save action distribution
    action_df = pd.DataFrame(list(action_counts.items()), columns=["action", "count"])
    action_df.to_csv(os.path.join(OUTPUT_DIR, f"{model_class.__name__}_actions.csv"), index=False)

    # ----------------------
    # Plot rewards
    # ----------------------
    plt.figure(figsize=(8,5))
    plt.bar(range(1, N_EPISODES+1), all_rewards, color="skyblue")
    plt.xlabel("Episode")
    plt.ylabel("Total Reward")
    plt.title(f"{model_class.__name__} Rewards per Episode")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, f"{model_class.__name__}_rewards.png"))
    plt.close()

    return all_rewards  # return rewards for combined plot

# ----------------------
# Run evaluation for all models
# ----------------------
combined_rewards = {}
for name, path in MODEL_PATHS.items():
    if name == "DQN":
        combined_rewards[name] = evaluate_model(DQN, path, features, raw_df)
    elif name == "PPO":
        combined_rewards[name] = evaluate_model(PPO, path, features, raw_df)
    elif name == "A2C":
        combined_rewards[name] = evaluate_model(A2C, path, features, raw_df)

# ----------------------
# Combined reward plot
# ----------------------
plt.figure(figsize=(10,6))
for name, rewards in combined_rewards.items():
    plt.plot(range(1, N_EPISODES+1), rewards, marker='o', label=name)
plt.xlabel("Episode")
plt.ylabel("Total Reward")
plt.title("Rewards Comparison: DQN vs PPO vs A2C")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "combined_rewards.png"))
plt.show()

