import requests
import json
import sys
import time
import os
import subprocess

# Ensure the Flask app is running before testing
def start_flask_app():
    os.chdir("/home/ubuntu/anuju_ota_backend")
    proc = subprocess.Popen(["python", "src/main.py"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    time.sleep(10)  # Give Flask app more time to start
    return proc

def stop_flask_app(proc):
    proc.terminate()
    proc.wait()

if __name__ == "__main__":
    # Clean up database before starting Flask app for a fresh test
    if os.path.exists("src/database/app.db"):
        os.remove("src/database/app.db")

    flask_proc = start_flask_app()

    try:
        # 1. Log in as the default admin user
        login_data = {"email": "admin@anuju.com", "password": "AdminPass123!"}
        response = requests.post("http://localhost:5000/api/auth/login", json=login_data)
        print("Login Status:", response.status_code)
        if response.status_code != 200:
            print("Login Error:", response.text)
            sys.exit(1)
        admin_token = response.json()["token"]
        admin_headers = {"Authorization": f"Bearer {admin_token}"}
        print("Logged in as admin.")

        # 2. Access admin users endpoint
        print("\nTesting admin users endpoint...")
        response = requests.get("http://localhost:5000/api/admin/users", headers=admin_headers)
        print("Admin Users Status:", response.status_code)
        if response.status_code == 200:
            print("SUCCESS: Admin users endpoint working.")
            users = response.json()
            print("Users in system:", len(users))
            if any(user["email"] == "admin@anuju.com" for user in users):
                print("Default admin user found in list.")
        else:
            print("ERROR: Admin users endpoint failed.", response.text)
            sys.exit(1)

        # 3. Test other admin endpoints (bookings, payments)
        print("\nTesting admin bookings endpoint...")
        response = requests.get("http://localhost:5000/api/admin/bookings", headers=admin_headers)
        print("Admin Bookings Status:", response.status_code)
        if response.status_code == 200:
            print("SUCCESS: Admin bookings endpoint working.")
        else:
            print("ERROR: Admin bookings endpoint failed.", response.text)
            sys.exit(1)

        print("\nTesting admin payments endpoint...")
        response = requests.get("http://localhost:5000/api/admin/payments", headers=admin_headers)
        print("Admin Payments Status:", response.status_code)
        if response.status_code == 200:
            print("SUCCESS: Admin payments endpoint working.")
        else:
            print("ERROR: Admin payments endpoint failed.", response.text)
            sys.exit(1)

    except requests.exceptions.ConnectionError as e:
        print(f"Connection Error: {e}. Make sure the Flask app is running.")
        sys.exit(1)
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        sys.exit(1)
    finally:
        stop_flask_app(flask_proc)


