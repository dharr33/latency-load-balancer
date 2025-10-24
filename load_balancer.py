import csv
import random
from request_gen import generate_requests
from worker import process_request

# Output CSV schema
COLUMNS = ["provider", "type", "model", "text", "status", "ts", "dims", "millis", "tokens"]

def load_balancer(num_requests=20, num_workers=4):
    """Distribute requests across workers and collect results."""
    requests = generate_requests(num_requests)
    results = []

    for req in requests:
        # Randomly assign to a worker (simulate balancing)
        worker_id = random.randint(1, num_workers)
        processed = process_request(req)
        processed["provider"] = req["provider"]  # keep provider identity
        results.append(processed)

    return results

def save_results(results, filename="output.csv"):
    """Save processed requests into CSV."""
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        for row in results:
            writer.writerow(row)

if __name__ == "__main__":
    results = load_balancer(num_requests=50, num_workers=4)
    save_results(results)
    print(f"Saved {len(results)} results to output.csv")
