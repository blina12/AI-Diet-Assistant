
import pandas as pd
import numpy as np
import joblib
import time

from pathlib import Path
from scipy.sparse import load_npz
from sklearn.neighbors import NearestNeighbors

from sklearn.metrics.pairwise import (
    cosine_similarity,
    cosine_distances
)


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models"


def train_knn():

    # 1. Load recipe features
    features = load_npz(
        DATA_DIR / "recipe_features.npz"
    )

    print("Feature matrix loaded!")
    print("Shape:", features.shape)

    print("\n--- FEATURE MATRIX DIMENSIONS ---")
    print("Number of recipes:", features.shape[0])
    print("Number of features:", features.shape[1])
    print("Non-zero elements:", features.nnz)

    # Sparse matrix density
    total_elements = (
        features.shape[0] * features.shape[1]
    )

    density = features.nnz / total_elements

    print("Density:", f"{density * 100:.4f}%")
    print("Sparsity:", f"{(1 - density) * 100:.4f}%")

    # Display a small part of the real feature matrix
    print("\n--- INPUT FEATURE MATRIX ---")

    sample = features[:5, :15].toarray()

    feature_table = pd.DataFrame(
        sample,
        columns=[
            f"F{i}" for i in range(sample.shape[1])
        ],
        index=[
            f"Recipe {i}" for i in range(sample.shape[0])
        ]
    )

    print(feature_table.round(4).to_string())

    # Cosine Similarity Matrix
    print("\n--- COSINE SIMILARITY MATRIX ---")

    sample_features = features[:5]

    similarity_matrix = cosine_similarity(
        sample_features
    )

    labels = [
        f"Recipe {i}"
        for i in range(sample_features.shape[0])
    ]

    similarity_table = pd.DataFrame(
        similarity_matrix,
        index=labels,
        columns=labels
    )

    print(
        similarity_table.round(4).to_string()
    )

    # Cosine Distance Matrix
    print("\n--- COSINE DISTANCE MATRIX ---")

    distance_matrix = cosine_distances(
        sample_features
    )

    distance_table = pd.DataFrame(
        distance_matrix,
        index=labels,
        columns=labels
    )

    print(
        distance_table.round(4).to_string()
    )

    # 2. Create KNN model
    model = NearestNeighbors(
        n_neighbors=10,
        metric="cosine",
        algorithm="brute",
        n_jobs=-1
    )

    # 3. Fit the model
    start_time = time.perf_counter()

    model.fit(features)

    fitting_time = time.perf_counter() - start_time

    print("\n--- KNN FITTING TIME ---")
    print(f"{fitting_time:.6f} seconds")

    print("KNN model fitted successfully!")

    # 4. Save the model
    joblib.dump(
        model,
        MODEL_DIR / "knn_model.pkl"
    )

    print("KNN model saved successfully!")

    return model


def find_similar_recipes(recipe_index, k=5):

    # Load recipes
    recipes = pd.read_csv(
        DATA_DIR / "recipes_cleaned.csv"
    )

    # Load feature matrix
    features = load_npz(
        DATA_DIR / "recipe_features.npz"
    )

    # Load KNN model
    model = joblib.load(
        MODEL_DIR / "knn_model.pkl"
    )

    if len(recipes) != features.shape[0]:
        raise ValueError(
            "Recipe and feature matrix sizes do not match."
        )

    if not 0 <= recipe_index < len(recipes):
        raise ValueError("Invalid recipe index.")

    if not 1 <= k < len(recipes):
        raise ValueError("Invalid K value.")

    # Select recipe vector
    recipe_vector = features[recipe_index]

    print("\n--- QUERY VECTOR ---")
    print("Shape:", recipe_vector.shape)
    print("Non-zero features:", recipe_vector.nnz)

    # Find nearest neighbors
    start_time = time.perf_counter()

    distances, indices = model.kneighbors(
        recipe_vector,
        n_neighbors=k + 1
    )

    search_time = time.perf_counter() - start_time

    print("\n--- NEIGHBOR SEARCH TIME ---")
    print(f"{search_time:.6f} seconds")

    # Exclude the original recipe
    results = [
        (idx, distance)
        for idx, distance in zip(
            indices[0], distances[0]
        )
        if idx != recipe_index
    ][:k]

    selected_indices = [
        idx for idx, distance in results
    ]

    recommendations = recipes.iloc[
        selected_indices
    ].copy()

    recommendations["distance"] = [
        distance
        for idx, distance in results
    ]

    recommendations["similarity"] = [
        1 - distance
        for idx, distance in results
    ]

    recommendations["rank"] = range(
        1, len(recommendations) + 1
    )

    print("\n--- SELECTED RECIPE ---")
    print(recipes.iloc[recipe_index]["name"])

    print("\n--- SIMILAR RECIPES ---")

    print(
        recommendations[
            [
                "rank",
                "name",
                "minutes",
                "distance",
                "similarity"
            ]
        ].round(4).to_string(index=False)
    )

    return recommendations


# Compare different K values
def compare_k_values(recipe_index=0):

    features = load_npz(
        DATA_DIR / "recipe_features.npz"
    )

    model = joblib.load(
        MODEL_DIR / "knn_model.pkl"
    )

    query = features[recipe_index]

    results = []

    for k in [1, 3, 5, 7, 10, 20]:

        if k >= features.shape[0]:
            continue

        start_time = time.perf_counter()

        distances, indices = model.kneighbors(
            query,
            n_neighbors=k + 1
        )

        execution_time = (
            time.perf_counter() - start_time
        )

        valid_distances = [
            distance
            for idx, distance in zip(
                indices[0], distances[0]
            )
            if idx != recipe_index
        ][:k]

        similarities = 1 - np.array(
            valid_distances
        )

        results.append({
            "K": k,
            "Neighbors": len(valid_distances),
            "Mean Distance": np.mean(valid_distances),
            "Mean Similarity": np.mean(similarities),
            "Min Similarity": np.min(similarities),
            "Max Similarity": np.max(similarities),
            "Time (s)": execution_time
        })

    comparison = pd.DataFrame(results)

    print("\n--- K VALUES COMPARISON ---")

    print(
        comparison.round(6).to_string(index=False)
    )

    comparison.to_csv(
        BASE_DIR / "knn_k_comparison.csv",
        index=False
    )

    return comparison


if __name__ == "__main__":

    train_knn()

    find_similar_recipes(
        recipe_index=0,
        k=5
    )

    compare_k_values(
        recipe_index=0
    )
