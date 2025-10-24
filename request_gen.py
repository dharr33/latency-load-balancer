import random
import time

# Provider → Model mapping with dimensions
MODEL_MAP = {
    "openai": [("text-embedding-3-large", 3072), ("text-embedding-3-small", 1536)],
    "cohere": [("embed-english-v3.0", 1024)],
    "jina": [("jina-embeddings-v3", 1024)],
    "google": [("text-embedding-005", 768)]
}

# Some dummy text queries
TEXT_POOL = [
    "which viruses are spread by saliva",
    "what is the capital of belgium",
    "explain neural networks in simple words",
    "benefits of regular meditation",
    "how does a load balancer work"
]

def generate_request():
    """Generate a single synthetic request with all required fields."""
    provider = random.choice(list(MODEL_MAP.keys()))
    model, dims = random.choice(MODEL_MAP[provider])
    text = random.choice(TEXT_POOL)

    request = {
        "provider": provider,
        "type": "query",
        "model": model,
        "text": text,
        "status": "ok",
        "ts": int(time.time() * 1000),  # epoch in ms
        "dims": dims,
        "millis": 0,   # to be filled by worker
        "tokens": len(text.split())
    }
    return request

def generate_requests(n=10):
    """Generate n requests."""
    return [generate_request() for _ in range(n)]

if __name__ == "__main__":
    # Quick test
    for req in generate_requests(5):
        print(req)
