
from models.decision_tree_model import predict_plan
from services.recommendation_service import recommend_recipes


PLAN_CONFIG = {

    "Quick & Easy": {
        "description": (
            "Simple recipes that fit a busy schedule."
        ),
        "max_cooking_time": 30
    },

    "Smart Meal Prep": {
        "description": (
            "Organize cooking in advance for busy days."
        ),
        "max_cooking_time": 90
    },

    "Home Cooking": {
        "description": (
            "Enjoy a variety of home-cooked recipes."
        ),
        "max_cooking_time": 90
    },

    "Flexible Lifestyle": {
        "description": (
            "Flexible recipe options for a changing routine."
        ),
        "max_cooking_time": 60
    }
}

 # integrimi real i dy algoritmeve, Decision Tree dhe KNN, per te krijuar nje plan ushqimor te personalizuar bazuar ne preferencat dhe rutinen e perdoruesit.
def generate_recommendations(user_data, k=15):

    # 1. Decision Tree prediction e percskton kategorin e planit 
    plan_type = predict_plan(user_data)

    # 2. Get plan configuration
    config = PLAN_CONFIG[plan_type]


# pastaj konfigurimi i kategorits perdoret pet te pershtat kufirin e kohes se gatimit
# knn perdor profilin e pershtatur per te rekomandu recetat 


    # 3. Adapt user profile
    adapted_profile = user_data.copy()

    adapted_profile["cooking_time"] = min(
        user_data["cooking_time"],
        config["max_cooking_time"]
    )

    # 4. KNN recommendations
    recipes, message = recommend_recipes(
        adapted_profile,
        k=k
    )

    # 5. Combine results
    result = {
        "plan_type": plan_type,
        "description": config["description"],
        "cooking_time": adapted_profile["cooking_time"],
        "recipes": recipes,
        "message": message,
        "total_recipes": len(recipes)
    }

    return result


if __name__ == "__main__":

    example_user = {

        "goal": "Make meal planning easier",

        "cooking_time": 40,

        "busy_days": 5,

        "routine_predictability":
            "Changes throughout the week",

        "meal_prep_preference":
            "I enjoy preparing meals in advance",

        "cooking_experience":
            "Intermediate",

        "favorite_foods":
            "chicken, rice, tomato",

        "disliked_foods":
            "mushroom, mushrooms",

        "favorite_cuisines": [
            "Mediterranean",
            "Italian"
        ],

        "food_preference":
            "No specific preference",

        "allergies": ""
    }

    result = generate_recommendations(
        example_user
    )

    print("\n--- HYBRID RECOMMENDATION ---")

    print("Plan:", result["plan_type"])

    print("Description:", result["description"])

    print("Cooking time:", result["cooking_time"])

    print("Total recipes:", result["total_recipes"])

    if result["message"]:
        print(result["message"])

    if not result["recipes"].empty:

        print("\n--- RECOMMENDED RECIPES ---")

        print(
            result["recipes"][
                ["name", "minutes", "similarity"]
            ].to_string(index=False)
        )
