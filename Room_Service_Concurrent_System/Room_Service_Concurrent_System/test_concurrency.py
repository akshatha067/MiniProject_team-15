"""Run this after the Flask app has created the database. Creates 20 test requests in parallel."""
from database import init_db, get_db
from engines.concurrency_engine import submit_requests_concurrently

init_db()
jobs = []
for i in range(20):
    # student_id, category, subcategory, description
    jobs.append((i % 50 + 1, "Plumbing", "Tap", f"Concurrent test request {i+1}"))

results = submit_requests_concurrently(jobs, max_workers=10)
created = [x for x in results if x["status"] == "created"]
errors = [x for x in results if x["status"] == "error"]
print(f"Requests submitted: {len(jobs)}")
print(f"Successfully created: {len(created)}")
print(f"Errors: {len(errors)}")
if errors:
    print("Error details:", errors)
db = get_db()
print("Total requests currently in database:", db.execute("SELECT COUNT(*) FROM service_requests").fetchone()[0])
db.close()
