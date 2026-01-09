import sqlite3

# Clean up duplicate modules
try:
    conn = sqlite3.connect('eco_quest.db')
    c = conn.cursor()
    
    # Keep only the first occurrence of each unique title
    c.execute('''
        DELETE FROM modules 
        WHERE id NOT IN (
            SELECT MIN(id) 
            FROM modules 
            GROUP BY title
        )
    ''')
    
    conn.commit()
    
    # Verify
    modules = c.execute('SELECT id, title FROM modules ORDER BY id').fetchall()
    print(f"Cleaned! Now have {len(modules)} modules:")
    for mod in modules:
        print(f"  - ID {mod[0]}: {mod[1]}")
    
    conn.close()
    print("\nDatabase cleaned successfully!")
    print("You can now run: python app.py")
    
except Exception as e:
    print(f"Error: {e}")
    print("\nIf database is locked, stop the Flask app first, then run this script.")
