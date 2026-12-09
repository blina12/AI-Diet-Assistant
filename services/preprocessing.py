
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "RAW_recipes.csv"

CLEANED_PATH = BASE_DIR / "data" / "recipes_cleaned.csv"


def load_recipes():

    return pd.read_csv(DATA_PATH)


def clean_recipes(df):

    df = df.copy()

    original_count = len(df)

    # 1. Select relevant columns
    columns = [
        "id",
        "name",
        "minutes",
        "tags",
        "nutrition",
        "n_steps",
        "steps",
        "description",
        "ingredients",
        "n_ingredients"
    ]

    df = df[columns].copy()

    # 2. Handle missing values
    df = df.dropna(subset=["name"])

    df["description"] = df["description"].fillna("")

    # 3. Remove duplicates
    df = df.drop_duplicates(subset=["id"])

    # 4. Remove invalid or impractical cooking times
    df = df[
        (df["minutes"] > 0) &
        (df["minutes"] <= 1440)
    ]

    # 5. Remove recipes without preparation steps
    df = df[df["n_steps"] > 0]

    # 6. Remove invalid ingredient counts
    df = df[df["n_ingredients"] > 0]

    # 7. Clean recipe names
    df["name"] = (
        df["name"]
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )

    df = df[df["name"] != ""]

    # 8. Reset index
    df = df.reset_index(drop=True)

    # 9. Print cleaning results
    print("\n--- DATA CLEANING RESULTS ---")

    print("Original recipes:", original_count)

    print("Cleaned recipes:", len(df))

    print("Removed recipes:", original_count - len(df))

    print("\n--- MISSING VALUES ---")
    print(df.isnull().sum())

    print("\n--- STATISTICAL SUMMARY ---")

    print(df[
        ["minutes", "n_steps", "n_ingredients"]
    ].describe())

    return df


def save_recipes(df):

    df.to_csv(CLEANED_PATH, index=False)

    print("\nDataset saved successfully!")

    print("Location:", CLEANED_PATH)


if __name__ == "__main__":

    recipes = load_recipes()

    cleaned_recipes = clean_recipes(recipes)

    save_recipes(cleaned_recipes)
