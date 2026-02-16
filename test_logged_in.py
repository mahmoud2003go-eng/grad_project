from app import create_app, db
from models import User, File
import os

app = create_app()
app.config['SERVER_NAME'] = 'localhost' # Needed for url_for without request context sometimes

with app.app_context():
    # Find a test user or create one
    user = User.query.first()
    if not user:
        user = User(email="test@example.com")
        user.set_password("password")
        db.session.add(user)
        db.session.commit()
    
    # Check if there's a file for analysis
    user_file = File.query.filter_by(user_id=user.id).first()
    
    client = app.test_client()
    with client.session_transaction() as sess:
        sess['_user_id'] = str(user.id)
        sess['lang'] = 'en'
    
    print(f"Testing Dashboard for user {user.email}...")
    response = client.get('/dashboard')
    
    if response.status_code == 200:
        print("SUCCESS: Dashboard loaded successfully with 200 OK.")
    else:
        print(f"FAILED: Dashboard returned {response.status_code}")
        # Capture full output for debugging
        with open("crash_debug.html", "wb") as f:
            f.write(response.data)
        print("Full response saved to crash_debug.html")

    # If failure, try to find why
    if response.status_code == 500:
        print("\nPossible causes found in analysis.py/dashboard.html fixes?")
        
print("--- TEST COMPLETE ---")
