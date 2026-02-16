import os
from flask import Flask
from flask_session import Session
from extensions import db, login_manager
from dotenv import load_dotenv

load_dotenv()

# Initialize extensions (Moved to extensions.py)

def create_app(test_config=None):
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-fallback')
    # Use absolute path for database to prevent connection issues
    base_dir = os.path.abspath(os.path.dirname(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(base_dir, 'database.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.path.join(os.getcwd(), 'uploads')
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024 # 16MB Max Limit
    app.config['SESSION_TYPE'] = 'filesystem'
    app.config['STRIPE_API_KEY'] = os.getenv('STRIPE_API_KEY')
    # Convert string 'True'/'False' from env to boolean
    app.config['STRIPE_SIMULATION_MODE'] = os.getenv('STRIPE_SIMULATION_MODE', 'True').lower() == 'true'
    
    # Handle File Too Large Error
    from flask import render_template
    from werkzeug.exceptions import RequestEntityTooLarge
    
    @app.errorhandler(RequestEntityTooLarge)
    def handle_file_too_large(e):
        return render_template('error.html', message="File is too large. Maximum size is 16MB."), 413

    
    if test_config:
        app.config.update(test_config)
    
    # Ensure upload directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    
    # User Loader Function (Robust implementation)
    from models import User
    @login_manager.user_loader
    def load_user(user_id):
        try:
            return User.query.get(int(user_id))
        except (ValueError, AttributeError):
            return None
    
    # Initialize Session
    Session(app)
    
    # Register Blueprints
    from routes import main_bp, auth_bp, dashboard_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    
    # Create Database Tables
    with app.app_context():
        db.create_all()
        
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
