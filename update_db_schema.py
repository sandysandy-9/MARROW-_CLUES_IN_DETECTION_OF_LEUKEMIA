import sqlite3

def update_db():
    db_path = 'database.db'
    print(f"Connecting to {db_path}...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        # Check if column already exists
        cursor.execute("PRAGMA table_info(history)")
        columns = [info[1] for info in cursor.fetchall()]
        
        if 'corrected_label' not in columns:
            print("Adding 'corrected_label' column to 'history' table...")
            cursor.execute("ALTER TABLE history ADD COLUMN corrected_label TEXT")
            conn.commit()
            print("Database updated successfully.")
        else:
            print("'corrected_label' column already exists.")
            
    except Exception as e:
        print(f"Error updating database: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    update_db()
