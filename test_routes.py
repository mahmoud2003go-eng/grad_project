from app import create_app
import traceback

app = create_app()
client = app.test_client()

routes_to_test = [
    '/',
    '/login',
    '/register',
    '/dashboard',
    '/upgrade',
    '/history'
]

print("--- ROUTE AUDIT START ---")
for route in routes_to_test:
    try:
        print(f"Testing route: {route} ...", end=" ")
        response = client.get(route)
        if response.status_code == 200:
            print("OK")
        elif response.status_code == 302:
            print(f"REDIRECT to {response.location}")
        else:
            print(f"FAILED with {response.status_code}")
            # If it's a 500, we might not get a traceback here unless we are in debug mode
            # But the test client usually captures exceptions if they bubble up
    except Exception as e:
        print("ERROR!")
        print(traceback.format_exc())
print("--- ROUTE AUDIT END ---")
