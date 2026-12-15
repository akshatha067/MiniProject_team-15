from database import get_db

# Engine 1: Service Request Management Engine
def create_request(student_id, category, subcategory, description):
    allowed = {
        "Plumbing": ["Tap", "Shower"],
        "Electrician": ["Light", "Fan"],
        "Room Service": ["Cleaning"],
        "Other": ["Carpenter", "Laundry", "Painter"],
    }
    if category not in allowed or subcategory not in allowed[category]:
        raise ValueError("Choose a valid request category and problem type.")
    db = get_db()
    try:
        # BEGIN IMMEDIATE obtains a write reservation before inserting.
        # This prevents two simultaneous writers from corrupting request records.
        db.execute("BEGIN IMMEDIATE")
        student = db.execute("SELECT student_id FROM students WHERE student_id=?", (student_id,)).fetchone()
        if not student:
            raise ValueError("Please select a valid student.")
        cur = db.execute("""
            INSERT INTO service_requests(student_id,category,subcategory,description)
            VALUES (?,?,?,?)
        """, (student_id, category, subcategory, description))
        request_id = cur.lastrowid
        db.commit()
        return request_id
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
