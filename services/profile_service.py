
import json

from contextlib import closing
from database.db import get_connection


def save_profile(user_id, profile_data):

    profile_json = json.dumps(
        profile_data,
        ensure_ascii=False
    )

    name = profile_data.get("name", "")

    with closing(get_connection()) as connection:

        cursor = connection.execute("""
            UPDATE users
            SET name = ?,
                profile_data = ?
            WHERE user_id = ?
        """, (name, profile_json, user_id))

        connection.commit()

        return cursor.rowcount > 0


def load_profile(user_id):

    with closing(get_connection()) as connection:

        user = connection.execute("""
            SELECT profile_data
            FROM users
            WHERE user_id = ?
        """, (user_id,)).fetchone()

    if user is None:

        return None

    if not user["profile_data"]:

        return None

    return json.loads(user["profile_data"])


def has_profile(user_id):

    return load_profile(user_id) is not None
