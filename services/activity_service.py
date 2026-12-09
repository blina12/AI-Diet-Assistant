
DAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
]


def generate_activity_plan(user_data):

    schedule = user_data.get("weekly_schedule", {})

    preferences = user_data.get(
        "activity_preference", []
    )

    preferred_days = user_data.get(
        "activity_days", []
    )

    activity_plan = {}

    activity_index = 0

    for day in DAYS:

        day_info = schedule.get(day, {})

        availability = day_info.get(
            "availability", "Regular day"
        )

        event = day_info.get("event", "")

        free_time = day_info.get(
            "free_time_minutes"
        )

        if availability in [
            "Busy day", "Very busy day"
        ]:

            activity = "Rest and relaxation"

        elif free_time == 0:

            activity = "No scheduled activity"

        elif preferred_days and day not in preferred_days:

            activity = "Free time or rest"

        elif preferences:

            activity = preferences[
                activity_index % len(preferences)
            ]

            activity_index += 1

        else:

            activity = "Free choice or relaxation"

        activity_plan[day] = {
            "availability": availability,
            "event": event,
            "activity": activity,
            "free_time_minutes": free_time
        }

    return activity_plan
