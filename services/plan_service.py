
import json

from datetime import date, timedelta
from contextlib import closing
from database.db import get_connection


def get_week_start():

    today = date.today()

    monday = today - timedelta(
        days=today.weekday()
    )

    return monday.isoformat()


def save_weekly_plan(user_id, result):

    week_start = get_week_start()

    plan_json = json.dumps(
        result,
        ensure_ascii=False
    )

    with closing(get_connection()) as connection:

        cursor = connection.execute("""
            INSERT INTO weekly_plans (
                user_id,
                week_start,
                plan_type,
                plan_data
            )
            VALUES (?, ?, ?, ?)
        """, (
            user_id,
            week_start,
            result["plan_type"],
            plan_json
        ))

        connection.commit()

        return cursor.lastrowid


def load_weekly_plan(user_id):

    week_start = get_week_start()

    with closing(get_connection()) as connection:

        row = connection.execute("""
            SELECT plan_data
            FROM weekly_plans
            WHERE user_id = ?
            AND week_start = ?
            ORDER BY plan_id DESC
            LIMIT 1
        """, (
            user_id,
            week_start
        )).fetchone()

    if row is None:

        return None

    return json.loads(row["plan_data"])
