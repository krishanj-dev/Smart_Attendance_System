import requests
import json

BASE_URL = "http://localhost:8000"

def test_generate_report():
    # Login to get token
    login_url = f"{BASE_URL}/api/login/"
    login_data = {"username": "admin", "password": "admin123"}
    login_res = requests.post(login_url, json=login_data)
    
    if login_res.status_code != 200:
        print(f"Login failed: {login_res.status_code}")
        print(login_res.text)
        return

    token = login_res.json()['access']
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    # Generate report
    generate_url = f"{BASE_URL}/api/reports/generate/"
    payload = {
        "report_type": "weekly",
        "faculty": "1",
        "subject": "",
        "start_date": "2026-02-01",
        "end_date": "2026-02-07",
        "student_id": ""
    }
    
    print(f"Sending request to {generate_url} with payload {payload}")
    response = requests.post(generate_url, json=payload, headers=headers)
    
    print(f"Status Code: {response.status_code}")
    print("Response Data:")
    try:
        print(json.dumps(response.json(), indent=2))
    except:
        print(response.text)

if __name__ == "__main__":
    test_generate_report()
