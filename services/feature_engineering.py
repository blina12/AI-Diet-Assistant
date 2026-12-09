
import pandas as pd
import numpy as np
import ast
import joblib

from pathlib import Path
from sklearn.preprocessing import MinMaxScaler
from sklearn.preprocessing import MultiLabelBinarizer
from scipy.sparse import csr_matrix, hstack, save_npz


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

MODEL_DIR = BASE_DIR / "models"


# Convert strings into Python lists
def parse_list(value):

    try:
        result = ast.literal_eval(value)

        if isinstance(result, list):
            return result

    except (ValueError, SyntaxError):
        pass

    return []


def prepare_features():

    # 1. Load cleaned dataset
    df = pd.read_csv(
        DATA_DIR / "recipes_cleaned.csv"
    )

    print("Recipes loaded:", len(df))

    # 2. Convert text into lists
    df["ingredients"] = df["ingredients"].apply(
        parse_list
    )

    df["tags"] = df["tags"].apply(
        parse_list
    )

    print("Ingredients and tags parsed!")

    # 3. Numerical features
    numerical_columns = [
        "minutes",
        "n_steps",
        "n_ingredients"
    ]

    scaler = MinMaxScaler()

    numerical_features = scaler.fit_transform(
        df[numerical_columns]
    )

    numerical_features = csr_matrix(
        numerical_features
    )

    # 4. Encode ingredients
    ingredient_encoder = MultiLabelBinarizer(
        sparse_output=True
    )

    ingredient_features = (
        ingredient_encoder.fit_transform(
            df["ingredients"]
        )
    )

    # 5. Encode tags
    tag_encoder = MultiLabelBinarizer(
        sparse_output=True
    )

    tag_features = tag_encoder.fit_transform(
        df["tags"]
    )

    # 6. Combine all features
    feature_matrix = hstack([
        numerical_features,
        ingredient_features,
        tag_features
    ], format="csr").astype(np.float32)

    # 7. Display results
    print("\n--- FEATURE ENGINEERING RESULTS ---")

    print("Numerical features:", 3)

    print(
        "Unique ingredients:",
        len(ingredient_encoder.classes_)
    )

    print(
        "Unique tags:",
        len(tag_encoder.classes_)
    )

    print(
        "Feature matrix shape:",
        feature_matrix.shape
    )

    print(
        "Non-zero elements:",
        feature_matrix.nnz
    )

    memory = (
        feature_matrix.data.nbytes
        + feature_matrix.indices.nbytes
        + feature_matrix.indptr.nbytes
    )

    print(
        "Matrix memory (MB):",
        round(memory / 1024**2, 2)
    )

    # 8. Save feature matrix
    save_npz(
        DATA_DIR / "recipe_features.npz",
        feature_matrix
    )

    # 9. Save preprocessing objects
    joblib.dump(
        scaler,
        MODEL_DIR / "scaler.pkl"
    )

    joblib.dump(
        ingredient_encoder,
        MODEL_DIR / "ingredient_encoder.pkl"
    )

    joblib.dump(
        tag_encoder,
        MODEL_DIR / "tag_encoder.pkl"
    )

    print("\nFeature engineering completed!")


if __name__ == "__main__":

    prepare_features()
