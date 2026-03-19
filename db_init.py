# db_init.py - Initialize database from schema

import sqlite3
import os

def init_database():
    """Create database and tables from schema.sql"""
    
    # Create database directory if not exists
    os.makedirs('database', exist_ok=True)
    
    # Connect to database (creates file if not exists)
    conn = sqlite3.connect('database/cyclenutri.db')
    cursor = conn.cursor()
    
    # Read schema file
    with open('database/schema.sql', 'r') as f:
        schema = f.read()
    
    # Execute schema to create tables
    cursor.executescript(schema)
    
    # Save changes
    conn.commit()
    conn.close()
    
    print("✓ Database initialized successfully!")
    print("✓ Location: database/cyclenutri.db")

if __name__ == '__main__':
    init_database()
