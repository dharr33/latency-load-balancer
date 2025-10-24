# download_dataset.py
from datasets import load_dataset

print("📥 Downloading dataset...")
ds = load_dataset("nixiesearch/embed-api-latency", split="train")
ds.to_csv("embed_api_latency.csv", index=False)
print("✅ Dataset saved as embed_api_latency.csv")
