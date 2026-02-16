from app import create_app
from extensions import db
import sqlite3
import os

def migrate_db():
    print("Starting migration...")
    base_dir = os.path.abspath(os.path.dirname(__file__))
    db_path = os.path.join(base_dir, 'database.db')
    
    if not os.path.exists(db_path):
        print("Database not found, nothing to migrate.")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check if column exists
    cursor.execute("PRAGMA table_info(file)")
    columns = [info[1] for info in cursor.fetchall()]
    
    if 'analysis_data' not in columns:
        print("Adding 'analysis_data' column to 'file' table...")
        try:
            cursor.execute("ALTER TABLE file ADD COLUMN analysis_data TEXT")
            conn.commit()
            print("Migration successful: Column added.")
        except Exception as e:
            print(f"Migration failed: {e}")
    else:
        print("Column 'analysis_data' already exists.")
        
    conn.close()

if __name__ == "__main__":
    migrate_db()
