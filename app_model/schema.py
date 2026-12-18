def create_user_table(conn):
    """Create the users table if it is not there yet."""
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,  
            fname         TEXT NOT NULL,
            lname         TEXT NOT NULL,
            username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role          TEXT DEFAULT 'user'
        )
    """)
    conn.commit()

conn = connect_database()
create_user_table(conn)
ensure_records(conn, Path(__file__).parent / "DATA" / "raw.csv")
