import sqlite3
import json

def check_db():
    conn = sqlite3.connect('programaz.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    print("--- PROJECTS ---")
    projects = c.execute("SELECT * FROM projects").fetchall()
    for p in projects:
        print(dict(p))
        
    print("\n--- CERTIFICATIONS ---")
    certs = c.execute("SELECT * FROM certifications").fetchall()
    for cert in certs:
        print(dict(cert))
        
    print("\n--- USERS ---")
    users = c.execute("SELECT id, username, xp, level FROM users").fetchall()
    for u in users:
        print(dict(u))
        
    conn.close()

if __name__ == '__main__':
    check_db()
