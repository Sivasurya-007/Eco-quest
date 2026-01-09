import sqlite3
import time

print("STOP the Flask app first (press Ctrl+C in the terminal running Flask)")
print("Then press Enter to continue...")
input()

conn = sqlite3.connect('eco_quest.db')
c = conn.cursor()

try:
    # Add level column if it doesn't exist
    c.execute('ALTER TABLE users ADD COLUMN level INTEGER DEFAULT 1')
    conn.commit()
    print("Level column added successfully!")
except sqlite3.OperationalError as e:
    if "duplicate column" in str(e):
        print("Level column already exists.")
    else:
        print(f"Error: {e}")

# Update all users' levels based on their points
users = c.execute('SELECT id, points FROM users').fetchall()
for user in users:
    user_id = user[0]
    points = user[1]
    new_level = int(points / 100) + 1
    c.execute('UPDATE users SET level = ? WHERE id = ?', (new_level, user_id))

conn.commit()

# Verify
users = c.execute('SELECT username, points, level FROM users').fetchall()
print(f"\nUpdated {len(users)} users:")
for user in users:
    print(f"  - {user[0]}: {user[1]} points → Level {user[2]}")

conn.close()
print("\nDatabase updated successfully!")
print("Now you can run: python app.py")
