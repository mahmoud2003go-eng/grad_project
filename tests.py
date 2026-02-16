import unittest
from app import create_app, db
from models import User

class DataPlatformTestCase(unittest.TestCase):
    def setUp(self):
        # Configure app for testing with in-memory DB
        self.app = create_app({
            'TESTING': True,
            'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
            'WTF_CSRF_ENABLED': False
        })
        self.client = self.app.test_client()
        
        with self.app.app_context():
            db.create_all()
            
    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_home_page(self):
        """Test that the home page loads correctly."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Data Platform', response.data) # Check for Brand Name (partial)

    def test_register_and_login(self):
        """Test user registration and login flow."""
        # Register
        response = self.client.post('/register', data={
            'email': 'test@example.com',
            'password': 'password123'
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        
        # Check if user exists in DB
        with self.app.app_context():
            user = User.query.filter_by(email='test@example.com').first()
            self.assertIsNotNone(user)
            self.assertEqual(user.plan, 'free')

        # Logout
        self.client.get('/logout', follow_redirects=True)

        # Login
        response = self.client.post('/login', data={
            'email': 'test@example.com',
            'password': 'password123'
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Dashboard', response.data)

    def test_access_denied_for_anon(self):
        """Test that dashboard is protected."""
        response = self.client.get('/dashboard')
        self.assertNotEqual(response.status_code, 200) # Should verify redirect code 302 usually
        self.assertEqual(response.status_code, 302)

if __name__ == '__main__':
    unittest.main()
