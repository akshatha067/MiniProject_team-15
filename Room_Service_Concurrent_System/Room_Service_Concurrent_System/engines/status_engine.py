from database import get_db

# Engine 4: Service Status and Monitoring Engine
VALID_STATUSES = {"Pending", "In Process", "Completed"}

def update_request_status(request_id, technician_id, status):
    if status not in VALID_STATUSES:
        raise ValueError("Invalid status.")
    db = get_db()
    try:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute(
            "SELECT request_id FROM service_requests WHERE request_id=? AND technician_id=?",
            (request_id, technician_id)
        ).fetchone()
        if not row:
            raise ValueError("This request is not assigned to the selected technician.")
        db.execute("""
            UPDATE service_requests SET status=?, updated_at=datetime('now','localtime')
            WHERE request_id=?
        """, (status, request_id))
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
