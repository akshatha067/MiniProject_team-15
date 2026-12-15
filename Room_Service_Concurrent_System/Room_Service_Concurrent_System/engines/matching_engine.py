from database import get_db

# Engine 2: Resource Availability and Skill Matching Engine
SKILL_MAP = {
    "Plumbing": "Plumbing",
    "Electrician": "Electrician",
    "Room Service": "Room Service",
    "Carpenter": "Carpenter",
    "Laundry": "Laundry",
    "Painter": "Painter",
}

def match_technician(request_id):
    db = get_db()
    try:
        db.execute("BEGIN IMMEDIATE")
        item = db.execute("SELECT * FROM service_requests WHERE request_id=?", (request_id,)).fetchone()
        if not item:
            raise ValueError("Request not found.")
        if item["status"] == "Completed":
            raise ValueError("Completed requests cannot be assigned again.")
        skill = SKILL_MAP.get(item["subcategory"], item["category"])
        # Greedy selection: choose the first least-loaded technician with the exact skill.
        tech = db.execute("""
            SELECT t.technician_id, t.name,
                   (SELECT COUNT(*) FROM service_requests r
                    WHERE r.technician_id=t.technician_id AND r.status!='Completed') AS active_jobs
            FROM technicians t
            WHERE t.skill=?
            ORDER BY active_jobs ASC, t.technician_id ASC
            LIMIT 1
        """, (skill,)).fetchone()
        if not tech:
            db.rollback()
            return None, f"No technician is registered with the skill: {skill}."
        db.execute("""
            UPDATE service_requests
            SET technician_id=?, status='Pending', updated_at=datetime('now','localtime')
            WHERE request_id=?
        """, (tech["technician_id"], request_id))
        db.commit()
        return tech["technician_id"], f"Request #{request_id} assigned to {tech['name']} ({skill})."
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
