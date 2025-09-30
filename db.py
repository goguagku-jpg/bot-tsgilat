import sqlite3
from contextlib import closing
from config import DB_PATH
import datetime

def get_db():
    return sqlite3.connect(DB_PATH)

def init_db():
    with closing(get_db()) as db:
        with open("schema.sql", "r") as f:
            db.executescript(f.read())
        db.commit()

def insert_user(user):
    with closing(get_db()) as db:
        cur = db.cursor()
        cur.execute("""
            INSERT INTO users (telegram_id, first_name, last_name, dob, nationality, passport_no, passport_expiry, phone, destination_country, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending', datetime('now'), datetime('now'))
        """, (
            user['telegram_id'], user['first_name'], user['last_name'], user['dob'], user['nationality'],
            user['passport_no'], user['passport_expiry'], user['phone'], user['destination_country']
        ))
        db.commit()
        return cur.lastrowid

def get_user(user_id):
    with closing(get_db()) as db:
        cur = db.cursor()
        cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        return cur.fetchone()

def list_pending():
    with closing(get_db()) as db:
        cur = db.cursor()
        cur.execute("SELECT * FROM users WHERE status = 'pending'")
        return cur.fetchall()

def update_status(user_id, status, status_msg=None, application_reference=None):
    with closing(get_db()) as db:
        cur = db.cursor()
        cur.execute("""
            UPDATE users SET status=?, status_msg=?, application_reference=?, updated_at=datetime('now') WHERE id=?
        """, (status, status_msg, application_reference, user_id))
        db.commit()

def take_pending():
    with closing(get_db()) as db:
        cur = db.cursor()
        cur.execute("SELECT * FROM users WHERE status = 'pending' ORDER BY created_at LIMIT 1")
        row = cur.fetchone()
        if row:
            cur.execute("UPDATE users SET status='in_progress', updated_at=datetime('now') WHERE id=?", (row[0],))
            db.commit()
        return row
