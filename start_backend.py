import subprocess
import os
import webbrowser
import time

print("Starting Public Grievance System...")

# Change to backend directory
os.chdir(r"C:\Users\polum\OneDrive\Desktop\publicgrievance\backend")

# Start backend
backend = subprocess.Popen(
    ["cmd", "/c", "venv\\Scripts\\activate && python app.py"],
    shell=True
)

time.sleep(5)

# Change to html directory
os.chdir(r"C:\Users\polum\OneDrive\Desktop\publicgrievance\public-html")

# Start frontend server
frontend = subprocess.Popen(
    ["cmd", "/c", "python -m http.server 8000"],
    shell=True
)

time.sleep(3)

# Open browser
webbrowser.open("http://localhost:8000")

print("System is running!")
print("Backend: http://localhost:5129")
print("Website: http://localhost:8000")
print("Admin: http://localhost:8000/admin.html")
print("\nPress Ctrl+C to stop...")

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\nShutting down...")
    backend.terminate()
    frontend.terminate()
    print("Done!")