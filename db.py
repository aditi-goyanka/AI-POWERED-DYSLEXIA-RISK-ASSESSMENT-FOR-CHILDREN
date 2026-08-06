import sqlite3

def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY, name TEXT, email TEXT, password TEXT)''')

    c.execute('''CREATE TABLE IF NOT EXISTS results
                 (user_id INTEGER PRIMARY KEY, eye REAL, writing REAL, cognitive REAL)''')

    conn.commit()
    conn.close()