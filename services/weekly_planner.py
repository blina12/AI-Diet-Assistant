
import ast

from services.hybrid_engine import generate_recommendations
from services.activity_service import generate_activity_plan
from services.hydration_service import generate_hydration_plan
from services.nutrition_service import extract_nutrition


DAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
]


MEAL_TAGS = {
    "Breakfast": {
        "breakfast", "brunch"
    },
    "Lunch": {
        "lunch", "lunch-snacks", "main-dish"
    },
    "Dinner": {
        "dinner", "main-dish"
    },
    "Snack": {
        "snacks", "snack"
    }
}


def get_tags(recipe):

    tags = recipe.get("tags", [])

    if isinstance(tags, str):
        try:
            tags = ast.literal_eval(tags)
        except (ValueError, SyntaxError):
            return set()

    return {
        str(tag).lower().strip()
        for tag in tags
    }


def select_recipe(
    recipes,
    meal_type,
    used_ids,
    max_minutes
):

    required_tags = MEAL_TAGS[meal_type]

    for recipe in recipes:

        recipe_id = recipe["id"]

        if recipe_id in used_ids:
            continue

        if recipe["minutes"] > max_minutes:
            continue

        tags = get_tags(recipe)

        if not tags.intersection(required_tags):
            continue

        # Avoid alcoholic beverage recipes
        if tags.intersection({
            "alcoholic", "cocktails"
        }):
            continue

        selected = recipe.copy()

        selected["meal_type"] = meal_type

        selected["nutrition_details"] = (
            extract_nutrition(
                selected.get("nutrition")
            )
        )

        used_ids.add(recipe_id)

        return selected

    return None


def generate_weekly_plan(user_data):

    result = generate_recommendations(
        user_data,
        k=500
    )

    recipes = result["recipes"].to_dict(
        orient="records"
    )

    activities = generate_activity_plan(user_data)

    hydration = generate_hydration_plan(user_data)

    weekly_plan = {}

    used_ids = set()

    for day in DAYS:

        day_info = activities.get(day, {})

        availability = day_info.get(
            "availability",
            "Regular day"
        )

        max_minutes = user_data["cooking_time"]

        if availability == "Very busy day":
            max_minutes = min(max_minutes, 20)

        elif availability == "Busy day":
            max_minutes = min(max_minutes, 30)

        daily_recipes = []

        for meal_type in MEAL_TAGS:

            recipe = select_recipe(
                recipes,
                meal_type,
                used_ids,
                max_minutes
            )

            if recipe is not None:
                daily_recipes.append(recipe)

            else:
                daily_recipes.append({
                    "meal_type": meal_type,
                    "unavailable": True
                })

       
        weekly_plan[day] = {
            "availability": availability,
            "event": day_info.get("event", ""),
            "recipe_options": daily_recipes,
            "activity": day_info.get(
                "activity", "Free time"
            ),
            "free_time_minutes": day_info.get(
                "free_time_minutes"
            ),
            "hydration": hydration
        }

    return {
        "plan_type": result["plan_type"],
        "description": result["description"],
        "weekly_plan": weekly_plan,
        "message": result["message"]
    }
