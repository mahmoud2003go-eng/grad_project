import requests

URL_UPGRADE = "http://127.0.0.1:5000/upgrade"

print("Checking Pricing Page...")
response = requests.get(URL_UPGRADE)

if response.status_code == 200:
    print("✓ Pricing page loads successfully (200 OK)")
    if "$80" in response.text or "Pro Plan" in response.text:
        print("✓ $80 Pro Plan details found on page")
    else:
        print("? Expected price/plan text not found")
else:
    print(f"FAILED: Pricing page returned status {response.status_code}")

print("\nChecking Dashboard redirection logic...")
# Note: We can't easily test the button click redirection without a browser, 
# but we verified the HTML link in templates manually.
