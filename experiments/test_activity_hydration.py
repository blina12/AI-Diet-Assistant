
from services.activity_service import generate_activity_plan
from services.hydration_service import generate_hydration_plan


user_data = {

    "weekly_schedule": {
        "Monday": {
            "availability": "Free day",
            "event": "",
            "free_time_minutes": 30
        },
        "Tuesday": {
            "availability": "Regular day",
            "event": "University",
            "free_time_minutes": 15
        },
        "Wednesday": {
            "availability": "Very busy day",
            "event": "Exam",
            "free_time_minutes": 0
        },
        "Thursday": {
            "availability": "Regular day",
            "event": "University",
            "free_time_minutes": 30
        },
        "Friday": {
            "availability": "Busy day",
            "event": "Work",
            "free_time_minutes": 15
        },
        "Saturday": {
            "availability": "Free day",
            "event": "",
            "free_time_minutes": 60
        },
        "Sunday": {
            "availability": "Free day",
            "event": "",
            "free_time_minutes": 45
        }
    },

    "activity_preference": [
        "Walking outdoors",
        "Cycling",
        "Dancing"
    ],

    "activity_days": [
        "Monday",
        "Tuesday",
        "Thursday",
        "Saturday",
        "Sunday"
    ],

    "hydration_reminders": "Yes",

    "hydration_routine": "I often forget"
}


activities = generate_activity_plan(user_data)

hydration = generate_hydration_plan(user_data)


print("\n--- WEEKLY ACTIVITY PLAN ---\n")

for day, details in activities.items():

    print("Day:", day)

    print("Schedule:", details["availability"])

    print("Commitments:", details["event"])

    print("Activity:", details["activity"])

    print("Available free time:",
          details["free_time_minutes"], "minutes")

    print("-" * 45)


print("\n--- HYDRATION REMINDERS ---\n")

for reminder in hydration:
    print(reminder)
