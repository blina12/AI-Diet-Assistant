
import pandas as pd
import numpy as np

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

rng = np.random.default_rng(42)

NUM_USERS = 5000


def determine_plan(
    cooking_time,
    busy_days,
    routine,
    meal_prep,
    experience
):

    if cooking_time <= 20:
        return "Quick & Easy"

    elif busy_days >= 4 and meal_prep == 2:
        return "Smart Meal Prep"

    elif routine == 2:
        return "Flexible Lifestyle"

    elif busy_days >= 5 and meal_prep == 0:
        return "Quick & Easy"

    elif cooking_time >= 40 and experience >= 1:
        return "Home Cooking"

    elif busy_days >= 3 and meal_prep >= 1:
        return "Smart Meal Prep"

    elif cooking_time >= 30 and busy_days <= 2:
        return "Home Cooking"

    else:
        return "Flexible Lifestyle"


def generate_dataset():

    users = []

    for i in range(NUM_USERS):

        cooking_time = int(
            rng.choice(np.arange(10, 91, 5))
        )

        busy_days = int(rng.integers(0, 8))

        routine = int(rng.integers(0, 3))

        meal_prep = int(rng.integers(0, 3))

        experience = int(rng.integers(0, 3))

        plan = determine_plan(
            cooking_time,
            busy_days,
            routine,
            meal_prep,
            experience
        )

        users.append({
            "cooking_time": cooking_time,
            "busy_days": busy_days,
            "routine_predictability": routine,
            "meal_prep_preference": meal_prep,
            "cooking_experience": experience,
            "plan": plan
        })

    df = pd.DataFrame(users)

    df = df.drop_duplicates().reset_index(drop=True)

    DATA_DIR.mkdir(exist_ok=True)

    df.to_csv(
        DATA_DIR / "user_profiles.csv",
        index=False
    )

    print("\n--- DATASET GENERATED ---")

    print("Total unique profiles:", len(df))

    print("\n--- FIRST 5 PROFILES ---")
    print(df.head())

    print("\n--- CLASS DISTRIBUTION ---")
    print(df["plan"].value_counts())

    print("\n--- MISSING VALUES ---")
    print(df.isnull().sum())

    print("\nDataset saved successfully!")


if __name__ == "__main__":
    generate_dataset()
