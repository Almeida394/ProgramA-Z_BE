import sqlite3
from config import Config

def migrate():
    conn = sqlite3.connect(Config.DATABASE)
    c = conn.cursor()
    
    try:
        print("Adding is_verified and verification_code to users table...")
        c.execute("ALTER TABLE users ADD COLUMN is_verified INTEGER DEFAULT 0")
        c.execute("ALTER TABLE users ADD COLUMN verification_code TEXT")
        conn.commit()
        print("Migration successful.")
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e):
            print("Columns already exist.")
        else:
            print(f"Migration error: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    migrate()
