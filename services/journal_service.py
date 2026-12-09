
from database.db import get_connection
from contextlib import closing


# create_user()	Krijon përdoruesin në databazë
#save_journal()	Ruan regjistrimin ditor
#get_user_history()	Merr historikun e përdoruesit
#delete_journal()	Fshin një regjistrim
#ON CONFLICT  nese useri regjistron dy her dicka per te njejten date, sistemi e ben uptade ne vend qe te krijoj dicka dubplikate

def create_user(name):

    with closing(get_connection()) as connection:

        cursor = connection.execute(
            "INSERT INTO users (name) VALUES (?)",
            (name,)
        )

        connection.commit()

        return cursor.lastrowid


def save_journal(
    user_id,
    date,
    routine_notes,
    activity_status,
    activity_notes,
    hydration_notes,
    recipe_feedback
):

    with closing(get_connection()) as connection:

        connection.execute("""
            INSERT INTO daily_journal (
                user_id,
                date,
                meal_notes,
                activity_status,
                activity_notes,
                hydration_notes,
                recipe_feedback
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT(user_id, date)
            DO UPDATE SET
                meal_notes = excluded.meal_notes,
                activity_status = excluded.activity_status,
                activity_notes = excluded.activity_notes,
                hydration_notes = excluded.hydration_notes,
                recipe_feedback = excluded.recipe_feedback
        """, (
            user_id,
            date,
            routine_notes,
            activity_status,
            activity_notes,
            hydration_notes,
            recipe_feedback
        ))

        connection.commit()


def get_user_history(user_id):

    with closing(get_connection()) as connection:

        rows = connection.execute("""
            SELECT *
            FROM daily_journal
            WHERE user_id = ?
            ORDER BY date DESC
        """, (user_id,)).fetchall()

        return [dict(row) for row in rows]


def delete_journal(user_id, date):

    with closing(get_connection()) as connection:

        connection.execute("""
            DELETE FROM daily_journal
            WHERE user_id = ? AND date = ?
        """, (user_id, date))

        connection.commit()


