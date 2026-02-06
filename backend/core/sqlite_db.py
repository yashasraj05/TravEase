import sqlite3
import os

# Define the database file path
# It will be created in your /backend/ folder
DB_FILE = os.path.join(os.path.dirname(__file__), 'travel.db')

class SQLiteDB:
    def __init__(self, db_file):
        self.db_file = db_file
        self.conn = None

    def connect(self):
        """Create a database connection."""
        try:
            self.conn = sqlite3.connect(self.db_file, check_same_thread=False)
            # Row factory to return results as dictionaries
            self.conn.row_factory = self.dict_factory
        except sqlite3.Error as e:
            print(f"Error connecting to database: {e}")
            raise

    def dict_factory(self, cursor, row):
        """Convert query results into dictionaries."""
        d = {}
        for idx, col in enumerate(cursor.description):
            d[col[0]] = row[idx]
        return d

    def execute(self, query, params=()):
        """Execute a query (INSERT, UPDATE, DELETE)"""
        try:
            if not self.conn:
                self.connect()
            cursor = self.conn.cursor()
            cursor.execute(query, params)
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Error executing query: {e}")
            return None

    def fetch_all(self, query, params=()):
        """Fetch all rows from a query."""
        try:
            if not self.conn:
                self.connect()
            cursor = self.conn.cursor()
            cursor.execute(query, params)
            return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error fetching all: {e}")
            return []

    def fetch_one(self, query, params=()):
        """Fetch a single row from a query."""
        try:
            if not self.conn:
                self.connect()
            cursor = self.conn.cursor()
            cursor.execute(query, params)
            return cursor.fetchone()
        except sqlite3.Error as e:
            print(f"Error fetching one: {e}")
            return None

def init_db():
    """
    Initializes the database and creates the table if it doesn't exist.
    This is the function your main.py is looking for.
    """
    
    # This is the SQL command to create your table
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS travel_combos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        category TEXT,
        base_price REAL,
        inclusions TEXT,
        created_at DATETIME,
        updated_at DATETIME
    );
    """
    
    db = SQLiteDB(DB_FILE)
    db.connect()
    db.execute(create_table_sql)
    print("Database initialized and table ensured.")

# Create a single, shared instance for your app to use
memory_db = SQLiteDB(DB_FILE)