
def generate_hydration_plan(user_data):

    reminders = user_data.get(
        "hydration_reminders", "Yes"
    )

    routine = user_data.get(
        "hydration_routine", "Sometimes"
    )

    if reminders == "No":
        return []

    hydration_plan = [
        "Morning: Keep water available.",
        "During the day: Remember to drink water.",
        "Evening: Drink according to your needs."
    ]

    if routine == "I often forget":

        hydration_plan.append(
            "Keep a water bottle nearby "
            "during lectures or work."
        )

    elif routine == "Sometimes":

        hydration_plan.append(
            "Take water with you when going out."
        )

    return hydration_plan
