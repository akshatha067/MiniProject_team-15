ROOMCARE - CONCURRENT SERVICE REQUEST AND DISPATCH MANAGEMENT SYSTEM
=====================================================================

WHAT IS INCLUDED
- 50 preloaded student records with student ID, name, email, room number and roommate.
- Technician database with skills and phone numbers.
- Student request creation and previous request history.
- Administrator dashboard with all student details and requests.
- Greedy skill matching: selects a matching technician with the fewest active jobs.
- Technician dashboard to update status: Pending, In Process, Completed.
- Concurrent request test that submits 20 requests using 10 worker threads.
- SQLite database is created automatically on first run.

REQUIREMENTS
- Python 3.10 or newer
- Visual Studio Code
- Internet only needed once if pip must download Flask. The app itself runs locally.

HOW TO RUN IN VS CODE (WINDOWS)
1. Extract the ZIP file.
2. Open VS Code.
3. Select File > Open Folder and choose the extracted Room_Service_Concurrent_System folder.
4. Open Terminal > New Terminal.
5. Create a virtual environment:
      py -m venv venv
6. Activate it in PowerShell:
      .\venv\Scripts\Activate.ps1
   If PowerShell blocks activation, run this once in that terminal:
      Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   Then activate again.
7. Install Flask:
      python -m pip install -r requirements.txt
8. Start the website:
      python app.py
9. Open this address in Chrome:
      http://127.0.0.1:5000

HOW TO DEMONSTRATE THE TASKS
TASK 1 - Student database and roommate allocation
- Open Admin.
- The dashboard lists all 50 student records, their room numbers and roommate names.
- The records are demo data and can be edited in database.py before the first run.

TASK 2 - Technician database
- Admin dashboard shows technician names, skills and phone numbers.
- Skills include Plumbing, Electrician, Room Service, Carpenter, Laundry and Painter.

TASK 3 - Problem request and history
- Open Student.
- Select a student, category and problem type, enter a description and submit.
- A unique request number is generated.
- Request history shows the student, technician and current status.

TASK 4 - Administrator skill matching
- Open Admin.
- Click "Assign technician" beside a request.
- The system matches the request to a technician with the required skill.
- If more than one technician has that skill, the greedy method chooses the one with the fewest active jobs.

TASK 5 - Technician status update
- Open Technician.
- Select a technician from the dropdown.
- Update an assigned job to Pending, In Process or Completed.
- The updated status appears in Student history and Admin dashboard.

HOW TO TEST CONCURRENT REQUESTS
1. Stop the web server with Ctrl+C.
2. In the VS Code terminal run:
      python test_concurrency.py
3. It submits 20 separate requests using 10 threads.
4. You should see the number successfully created and the total request count.
5. Start the website again using:
      python app.py

CONCURRENCY EXPLANATION FOR DEMO
- ThreadPoolExecutor runs multiple request-creation jobs at the same time.
- Each request uses its own SQLite connection.
- SQLite WAL mode supports readers while a write is in progress.
- BEGIN IMMEDIATE serializes competing write transactions safely, preventing request ID/data conflicts.
- Flask is started with threaded=True so it can handle multiple incoming browser requests.

IMPORTANT
- This is a local academic demonstration, not a production hostel system.
- Student and technician records are sample data.
- There is no password/login authentication in this demo; use the navigation links to demonstrate each role.
- To reset all requests, stop the server and delete service_system.db. The database will be recreated with 50 students and technicians next time app.py starts.
- Do not delete the database if you want to preserve request history.
