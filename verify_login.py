import requests

URL = "http://127.0.0.1:5000/login"
print(f"Testing {URL}...")

try:
    # 1. GET Request
    response = requests.get(URL)
    print(f"GET Status Code: {response.status_code}")
    if response.status_code == 200:
        print("GET Request: SUCCESS")
    else:
        print("GET Request: FAILED")
        print(response.text[:200])

    # 2. POST Request (Simulate Login)
    # We use a session to handle cookies/csrf if present (WTF-CSRF disabled in tests but enabled in app)
    # For now just check if it crashes (500)
    data = {'email': 'test@example.com', 'password': 'password123'}
    response = requests.post(URL, data=data)
    print(f"POST Status Code: {response.status_code}")
    
    if response.status_code == 500:
        print("POST Request: CRASHED (Internal Server Error)")
    elif response.status_code == 200 or response.status_code == 302:
        print("POST Request: SUCCESS (No Crash)")
    else:
        print(f"POST Request: Unexpected Code {response.status_code}")

except Exception as e:
    print(f"Connection Error: {e}")
