import time
import random

def process_request(request):
    """Simulate a worker processing the request."""
    start = time.time()
    # Simulate work (random latency between 100ms and 500ms)
    time.sleep(random.uniform(0.1, 0.5))
    elapsed = int((time.time() - start) * 1000)
    
    # Update the request with processing time
    request["millis"] = elapsed

    # Randomly mark some requests as failed (optional realism)
    if random.random() < 0.05:  # 5% failure rate
        request["status"] = "fail"

    return request

if __name__ == "__main__":
    # Quick test
    sample = {
        "provider": "openai",
        "type": "query",
        "model": "text-embedding-3-large",
        "text": "sample test",
        "status": "ok",
        "ts": int(time.time() * 1000),
        "dims": 3072,
        "millis": 0,
        "tokens": 2
    }
    print(process_request(sample))
