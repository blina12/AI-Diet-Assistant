
import pandas as pd
import numpy as np
import joblib
import ast
import re

from functools import lru_cache
from pathlib import Path
from scipy.sparse import load_npz, csr_matrix
from sklearn.neighbors import NearestNeighbors


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models"


CUISINE_MAP = {
    "Mediterranean": ["mediterranean"],
    "Italian": ["italian"],
    "Balkan": ["eastern-european", "greek"],
    "Asian": ["asian", "chinese", "japanese", "thai"],
    "Mexican": ["mexican"],
    "Indian": ["indian"],
    "Middle Eastern": ["middle-eastern"],
    "American": ["american"],
    "International": []
}


def parse_list(value):

    try:
        result = ast.literal_eval(value)

        if isinstance(result, list):
            return result

    except (ValueError, SyntaxError):
        pass

    return []


def parse_preferences(value):

    return [
        item.strip().lower()
        for item in re.split(r"[,;\n]+", value)
        if item.strip()
    ]


def matches(term, ingredient):

    return bool(re.search(
        r"\b" + re.escape(term) + r"\b",
        ingredient.lower()
    ))


@lru_cache(maxsize=1)
def load_resources():

    recipes = pd.read_csv(
        DATA_DIR / "recipes_cleaned.csv"
    )

    features = load_npz(
        DATA_DIR / "recipe_features.npz"
    )

    ingredient_encoder = joblib.load(
        MODEL_DIR / "ingredient_encoder.pkl"
    )

    tag_encoder = joblib.load(
        MODEL_DIR / "tag_encoder.pkl"
    )

    recipes["ingredients"] = recipes[
        "ingredients"
    ].apply(parse_list)

    recipes["tags"] = recipes[
        "tags"
    ].apply(parse_list)

    if len(recipes) != features.shape[0]:
        raise ValueError(
            "Recipes and feature matrix do not match."
        )

    return (
        recipes,
        features,
        ingredient_encoder,
        tag_encoder
    )


def recommend_recipes(user_data, k=10):

    (
        recipes,
        features,
        ingredient_encoder,
        tag_encoder
    ) = load_resources()

    # 1. Read user preferences
    cooking_time = user_data["cooking_time"]

    favorites = parse_preferences(
        user_data.get("favorite_foods", "")
    )

    disliked = parse_preferences(
        user_data.get("disliked_foods", "")
    )

    cuisines = user_data.get(
        "favorite_cuisines", []
    )

    food_preference = user_data.get(
        "food_preference",
        "No specific preference"
    )

    allergies = user_data.get("allergies", "").strip()

    # Dataset cannot verify allergen safety
    if allergies:
        return pd.DataFrame(), (
            "Allergen safety cannot be verified "
            "with the current recipe dataset."
        )

    # 2. Filter by available cooking time
    candidates = recipes[
        recipes["minutes"] <= cooking_time
    ].copy()

    # 3. Filter food preferences
    required_tags = {
        "Vegetarian": "vegetarian",
        "Vegan": "vegan",
        "Pescatarian": "pescatarian"
    }

    if food_preference in required_tags:

        required = required_tags[food_preference]

        candidates = candidates[
            candidates["tags"].apply(
                lambda tags: required in tags
            )
        ]

      # 4. Remove disliked ingredients
    if disliked:

        candidates = candidates[
            ~candidates.apply(
                lambda row: any(
                    matches(term, text)
                    for term in disliked
                    for text in [
                        row["name"],
                        *row["ingredients"]
                    ]
                ),
                axis=1
            )
        ]

    # 5. Build personalized ingredient features
    from scipy.sparse import hstack

    candidate_rows = candidates.index.to_numpy()

    ingredient_count = len(
        ingredient_encoder.classes_
    )

    ingredient_matrix = features[
        candidate_rows,
        3:3 + ingredient_count
    ]

    tag_matrix = features[
        candidate_rows,
        3 + ingredient_count:
    ]

    preference_columns = []

    # One feature per favorite ingredient
    for favorite in favorites:

        matching_indices = [
            i
            for i, ingredient in enumerate(
                ingredient_encoder.classes_
            )
            if matches(favorite, ingredient)
        ]

        if matching_indices:

            column = ingredient_matrix[
                :, matching_indices
            ].sum(axis=1)

            column = np.asarray(column) > 0

            preference_columns.append(
                csr_matrix(column.astype(np.float32))
            )

    # One feature per favorite cuisine
    known_tags = {
        tag: i
        for i, tag in enumerate(tag_encoder.classes_)
    }

    for cuisine in cuisines:

        matching_indices = [
            known_tags[tag]
            for tag in CUISINE_MAP.get(cuisine, [])
            if tag in known_tags
        ]

        if matching_indices:

            column = tag_matrix[
                :, matching_indices
            ].sum(axis=1)

            column = np.asarray(column) > 0

            preference_columns.append(
                csr_matrix(column.astype(np.float32))
            )

    # 6. Build personalized feature matrix
    if preference_columns:

        candidate_features = hstack(
            preference_columns,
            format="csr"
        )

        query = csr_matrix(
            np.ones(
                (1, len(preference_columns)),
                dtype=np.float32
            )
        )

    else:

        candidate_features = csr_matrix(
            (len(candidates), 1)
        )

        query = csr_matrix((1, 1))

    print("Filtered candidates:", len(candidates))
    print("Personalized features:", query.shape[1])


    # 8. Fallback when no preferences match
    if query.nnz == 0:

        results = candidates.sample(
            n=min(k, len(candidates)),
            random_state=42
        ).copy()

        results["similarity"] = np.nan

        return results, (
            "No matching preference features. "
            "Showing recipes from filtered candidates."
        )

    # 9. Personalized KNN
    model = NearestNeighbors(
        metric="cosine",
        algorithm="brute", # kerkimi bazhohet ne krahasimin e vektoreve
        n_jobs=-1 #lejon perdorimin e burimeve te disponushme te procesorit per paralelizim
    )

    model.fit(candidate_features)

# distances permban distancat e  llogaritura mes vektorit dhe preferencave te userit, indicates permban pozicionet e recetave te rekomanduara 
    distances, indices = model.kneighbors(
        query,
        n_neighbors=min(k, len(candidates))
    )

    # 10. Return recommended recipes
    results = candidates.iloc[
        indices[0]
    ].copy()

    results["similarity"] = 1 - distances[0] # dmth accuracy 100%

    return results, None


if __name__ == "__main__":

    example_user = {
        "cooking_time": 40,
        "favorite_foods": "chicken, rice, tomato",
        "disliked_foods": "mushrooms",
        "favorite_cuisines": [
            "Mediterranean",
            "Italian"
        ],
        "food_preference": "No specific preference",
        "allergies": ""
    }

    results, message = recommend_recipes(
        example_user,
        k=10
    )

    if message:
        print(message)

    if not results.empty:

        print("\n--- PERSONALIZED RECOMMENDATIONS ---")

        print(
            results[
                ["name", "minutes", "similarity"]
            ].to_string(index=False)
        )
