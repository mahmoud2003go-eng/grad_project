import requests

URL_LOGIN = "http://127.0.0.1:5000/login"
URL_UPLOAD = "http://127.0.0.1:5000/upload"

# Create a session to persist cookies
s = requests.Session()

# 1. Login as Free User (using the one created in tests: test@example.com / password123)
# If it doesn't exist, we register it first
print("Attempting to login as 'test@example.com'...")
login_payload = {'email': 'test@example.com', 'password': 'password123'}
login_response = s.post(URL_LOGIN, data=login_payload)

if login_response.status_code == 200 and "Dashboard" in login_response.text:
    print("Login Successful.")
else:
    print("Login Failed or Redirected unexpected. Trying to register...")
    s.post("http://127.0.0.1:5000/register", data=login_payload)
    login_response = s.post(URL_LOGIN, data=login_payload)
    print("Login retry status:", login_response.status_code)

# 2. Upload a Dummy CSV
files = {'file': ('test_data.csv', 'col1,col2\n1,2\n3,4')}
print("Attempting upload...")
upload_response = s.post(URL_UPLOAD, files=files)

print(f"Upload Status Code: {upload_response.status_code}")
if upload_response.status_code == 200:
    print("Upload Request: SUCCESS")
    if "test_data.csv" in upload_response.text:
        print("✓ File verified in Dashboard list")
    else:
        print("? File not seen in immediate response text (might be redirect)")
elif upload_response.status_code == 302:
    # Redirect usually means success in this app (redirects to dashboard)
    print("Upload Request: SUCCESS (Redirected)")
else:
    print(f"Upload Request: FAILED (Status {upload_response.status_code})")
    print("Response Text Preview:")
    print(upload_response.text[:1000])
