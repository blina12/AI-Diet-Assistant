
import bcrypt
import sqlite3

from contextlib import closing
from database.db import get_connection


def register_user(username, password):

    username = username.strip().lower()

    if len(username) < 3:

        return False, "Username must have at least 3 characters."

    if len(password) < 8:

        return False, "Password must have at least 8 characters."

    if len(password.encode("utf-8")) > 72:

        return False, "Password is too long."

    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    try:

        with closing(get_connection()) as connection:

            connection.execute("""
                INSERT INTO users (
                    username,
                    password_hash
                )
                VALUES (?, ?)
            """, (username, password_hash))

            connection.commit()

        return True, "Account created successfully!"

    except sqlite3.IntegrityError:

        return False, "Username already exists."


def login_user(username, password):

    username = username.strip().lower()

    if len(password.encode("utf-8")) > 72:
        return None

    with closing(get_connection()) as connection:

        user = connection.execute("""
            SELECT *
            FROM users
            WHERE username = ?
        """, (username,)).fetchone()

    if user is None:

        return None

    if not user["password_hash"]:

        return None

    valid_password = bcrypt.checkpw(
        password.encode("utf-8"),
        user["password_hash"].encode("utf-8")
    )

    if not valid_password:

        return None

    return {
        "user_id": user["user_id"],
        "username": user["username"],
        "name": user["name"]
    }
