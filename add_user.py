from app import create_app, db
from models import User

app = create_app()

with app.app_context():
    # Check if user exists
    user = User.query.filter_by(email='mahmoud@example.com').first()
    if user:
        print(f"User already exists with ID: {user.id}")
        user.plan = 'paid'
        db.session.commit()
        print("Updated plan to PAID.")
    else:
        # Create new user
        new_user = User(email='mahmoud@example.com', plan='paid')
        new_user.set_password('password123') # Default password
        db.session.add(new_user)
        db.session.commit()
        print(f"User created successfully!")
        print(f"ID: {new_user.id}")
        print(f"Email: {new_user.email}")
        print(f"Password: password123")
