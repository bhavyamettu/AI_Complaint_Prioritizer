
import sqlite3
import os
from config import Config


def get_db_connection():
    db_directory = os.path.dirname(Config.DATABASE_PATH)

    if db_directory:
        os.makedirs(db_directory, exist_ok=True)

    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def init_db():
    schema_file = os.path.join(
        os.path.dirname(__file__),
        "schema.sql"
    )

    with open(schema_file, "r", encoding="utf-8") as file:
        schema = file.read()

    conn = get_db_connection()

    try:
        conn.executescript(schema)
        conn.commit()
    finally:
        conn.close()


def query_db(query, args=(), one=False):
    conn = get_db_connection()

    try:
        cursor = conn.execute(query, args)
        rows = cursor.fetchall()

        return (rows[0] if rows else None) if one else rows
    finally:
        conn.close()


def execute_db(query, args=()):
    conn = get_db_connection()

    try:
        cursor = conn.execute(query, args)
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()
