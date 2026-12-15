from concurrent.futures import ThreadPoolExecutor, as_completed
from engines.request_engine import create_request

# Engine 3: Concurrent Processing and Synchronization Engine
def submit_requests_concurrently(jobs, max_workers=10):
    """Run independent request submissions in parallel and return created IDs/errors."""
    results = []
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = [pool.submit(create_request, *job) for job in jobs]
        for future in as_completed(futures):
            try:
                results.append({"status": "created", "request_id": future.result()})
            except Exception as exc:
                results.append({"status": "error", "message": str(exc)})
    return results
