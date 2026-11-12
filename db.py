"""SQLite helpers. All database access uses ordinary SQL queries."""

import os
import sqlite3

DATABASE = os.environ.get("DATABASE_PATH", "database.db")


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.row_factory = sqlite3.Row
    return connection


def query(sql, params=()):
    connection = get_connection()
    try:
        return connection.execute(sql, params).fetchall()
    finally:
        connection.close()


def execute(sql, params=()):
    connection = get_connection()
    try:
        result = connection.execute(sql, params)
        connection.commit()
        return result.lastrowid
    finally:
        connection.close()
