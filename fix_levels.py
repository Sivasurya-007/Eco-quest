import sqlite3

# Fix user levels based on their points
try:
    conn = sqlite3.connect('eco_quest.db')
    c = conn.cursor()
    
    # Get all users and update their levels
    users = c.execute('SELECT id, points FROM users').fetchall()
    
    for user in users:
        user_id = user[0]
        points = user[1]
        new_level = int(points / 100) + 1
        c.execute('UPDATE users SET level = ? WHERE id = ?', (new_level, user_id))
    
    conn.commit()
    
    # Verify
    users = c.execute('SELECT username, points, level FROM users').fetchall()
    print(f"Updated {len(users)} users:")
    for user in users:
        print(f"  - {user[0]}: {user[1]} points → Level {user[2]}")
    
    conn.close()
    print("\nUser levels fixed successfully!")
    
except Exception as e:
    print(f"Error: {e}")
    print("\nIf database is locked, stop the Flask app first, then run this script.")
