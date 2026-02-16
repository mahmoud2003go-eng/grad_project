from app import create_app, login_manager

print("--- DEBUG START ---")
app = create_app()
print(f"Login Manager: {login_manager}")
print(f"User Loader Callback: {login_manager._user_callback}")

if login_manager._user_callback is None:
    print("FATAL: User loader is missing!")
else:
    print("SUCCESS: User loader is registered.")
print("--- DEBUG END ---")
