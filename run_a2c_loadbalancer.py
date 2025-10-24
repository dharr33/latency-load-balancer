# run_a2c_loadbalancer.py

import os
import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="stable_baselines3")

from stable_baselines3 import A2C
import gym
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), "env"))

from cloud_edge_env import CloudEdgeEnv

def main():
    # Initialize environment
    env = CloudEdgeEnv()  

    # Load trained A2C model
    model_path = "trained_models/A2C_model.zip"
    if not os.path.exists(model_path):
        print(f"Model file not found: {model_path}")
        return

    model = A2C.load(model_path, env=env)

    # Reset environment
    obs = env.reset()
    done = False
    step = 0
    total_reward = 0

    print("Running A2C model on Cloud-Edge Environment...\n")

    while not done:
        # Predict action
        action, _states = model.predict(obs, deterministic=True)

        # Take action in environment
        obs, reward, done, info = env.step(action)
        total_reward += reward
        step += 1

        # Print step info
        print(f"Step {step}:")
        print(f"  Action taken: {action}")
        print(f"  Reward: {reward}")
        print(f"  Latency: {info['latency']}")
        print(f"  Server load: {info['server_load']}")
        print("-------------------------------")

    print(f"\nSimulation finished after {step} steps.")
    print(f"Total reward: {total_reward}")

if __name__ == "__main__":
    main()
