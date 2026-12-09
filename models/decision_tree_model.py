
import pandas as pd
import joblib
import matplotlib.pyplot as plt
import time

from pathlib import Path

from sklearn.tree import (
    DecisionTreeClassifier,
    plot_tree,
    export_text
)

from sklearn.model_selection import train_test_split

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    ConfusionMatrixDisplay,
    confusion_matrix
)


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models"


FEATURES = [
    "cooking_time",
    "busy_days",
    "routine_predictability",
    "meal_prep_preference",
    "cooking_experience"
]


# Encode questionnaire answers
ROUTINE_MAP = {
    "Mostly consistent": 0,
    "Changes throughout the week": 1,
    "Very unpredictable": 2
}

MEAL_PREP_MAP = {
    "I prefer freshly prepared meals": 0,
    "Sometimes, depending on my schedule": 1,
    "I enjoy preparing meals in advance": 2
}

EXPERIENCE_MAP = {
    "Beginner": 0,
    "Intermediate": 1,
    "Advanced": 2
}


def train_decision_tree():

    # 1. Load dataset
    df = pd.read_csv(
        DATA_DIR / "user_profiles.csv"
    )

    print("User profiles loaded:", len(df))

    # 2. Separate features and target
    X = df[FEATURES]  #atributet hyrese
    y = df["plan"]  # klasen qe algoritm do te mesoje te parashikoje

    print("\n--- INPUT FEATURE MATRIX ---")
    print(X.head(10).to_string(index=False))

    print("\n--- MATRIX DIMENSIONS ---")
    print("Rows:", X.shape[0])
    print("Columns:", X.shape[1])

    print("\n--- TARGET CLASSES ---")
    print(y.value_counts().to_string())

    # 3. Split dataset  training 80% and testing 20%
    X_train, X_test, y_train, y_test = (
        train_test_split(
            X,
            y,
            test_size=0.2,
            random_state=42,
            stratify=y
        )
    )

    print("\n--- TRAINING AND TESTING ---")
    print("Training profiles:", len(X_train))
    print("Testing profiles:", len(X_test))

    # 4. Initialize Decision Tree konfigurimi i modelit
    model = DecisionTreeClassifier(
        criterion="gini",
        max_depth=10,
        random_state=42
    )

    # 5. Train model ndertimi i pemes
    start_time = time.perf_counter()

    model.fit(X_train, y_train)

    training_time = time.perf_counter() - start_time

    print("\n--- TRAINING TIME ---")
    print(f"{training_time:.6f} seconds")

    # 6. Make predictions
    start_time = time.perf_counter()

    predictions = model.predict(X_test)

    prediction_time = time.perf_counter() - start_time

    print("\n--- PREDICTION TIME ---")
    print(f"{prediction_time:.6f} seconds")

    # 7. Evaluate model
    print("\n--- MODEL EVALUATION ---")

    print(
        "Training accuracy:",
        model.score(X_train, y_train)
    )

    print(
        "Testing accuracy:",
        accuracy_score(y_test, predictions)
    )

    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0
        )
    )

    print("Tree depth:", model.get_depth())
    print("Number of leaves:", model.get_n_leaves())

    # Confusion Matrix in terminal
    print("\n--- CONFUSION MATRIX ---")

    cm = confusion_matrix(
        y_test,
        predictions,
        labels=model.classes_
    )

    cm_df = pd.DataFrame(
        cm,
        index=model.classes_,
        columns=model.classes_
    )

    print("Rows: Actual classes")
    print("Columns: Predicted classes")
    print(cm_df.to_string())

    # Compare actual and predicted classes
    print("\n--- ACTUAL VS PREDICTED ---")

    comparison = pd.DataFrame({
        "Actual": y_test.to_numpy(),
        "Predicted": predictions
    })

    comparison["Correct"] = (
        comparison["Actual"] ==
        comparison["Predicted"]
    )

    print(comparison.head(15).to_string(index=False))

    # Decision Tree Rules
    print("\n--- DECISION TREE RULES ---")

    rules = export_text(
        model,
        feature_names=FEATURES
    )

    print(rules)

    # Gini Index for each node
    print("\n--- GINI INDEX PER NODE ---")

    tree = model.tree_

    node_results = []

    for node in range(tree.node_count):

        feature_index = tree.feature[node]

        feature_name = (
            FEATURES[feature_index]
            if feature_index >= 0
            else "Leaf"
        )

        node_results.append({
            "Node": node,
            "Samples": tree.n_node_samples[node],
            "Gini": tree.impurity[node],
            "Feature": feature_name,
            "Threshold": (
                tree.threshold[node]
                if feature_index >= 0
                else None
            )
        })

    gini_table = pd.DataFrame(node_results)

    print(
        gini_table.round(4).to_string(index=False)
    )

    # Weighted Gini and impurity reduction
    print("\n--- WEIGHTED GINI AND GINI GAIN ---")

    split_results = []

    for node in range(tree.node_count):

        left = tree.children_left[node]
        right = tree.children_right[node]

        # Skip leaf nodes
        if left == -1 or right == -1:
            continue

        n = tree.weighted_n_node_samples[node]
        n_left = tree.weighted_n_node_samples[left]
        n_right = tree.weighted_n_node_samples[right]

        parent_gini = tree.impurity[node]
        left_gini = tree.impurity[left]
        right_gini = tree.impurity[right]

        weighted_gini = (
            (n_left / n) * left_gini
            + (n_right / n) * right_gini
        )

        gini_gain = parent_gini - weighted_gini

        split_results.append({
            "Node": node,
            "Feature": FEATURES[tree.feature[node]],
            "Parent Gini": parent_gini,
            "Left Gini": left_gini,
            "Right Gini": right_gini,
            "Weighted Gini": weighted_gini,
            "Gini Gain": gini_gain
        })

    split_table = pd.DataFrame(split_results)

    print(
        split_table.round(4).to_string(index=False)
    )

    # 8. Feature importance
    importance = pd.DataFrame({
        "feature": FEATURES,
        "importance": model.feature_importances_
    }).sort_values(
        by="importance",
        ascending=False
    )

    print("\n--- FEATURE IMPORTANCE ---")
    print(importance.to_string(index=False))

    # 9. Save model
    joblib.dump(
        model,
        MODEL_DIR / "decision_tree_model.pkl"
    )

    print("\nDecision Tree saved successfully!")

    # 10. Visualize Decision Tree
    plt.figure(figsize=(24, 12))

    plot_tree(
        model,
        feature_names=FEATURES,
        class_names=model.classes_.tolist(),
        filled=True,
        rounded=True,
        max_depth=3,
        fontsize=9
    )

    plt.title("Decision Tree - Weekly Plan Classification")

    plt.savefig(
        MODEL_DIR / "decision_tree.png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.close()

    # 11. Confusion Matrix
    ConfusionMatrixDisplay.from_predictions(
        y_test,
        predictions,
        cmap="Greens",
        xticks_rotation=30
    )

    plt.title("Decision Tree - Confusion Matrix")

    plt.savefig(
        MODEL_DIR / "confusion_matrix.png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.close()

    print("Visualizations saved successfully!")

    return model


# algoritmi ne app real, brenda ndodhin 3 procese
def predict_plan(user_data):

    #ngarkimi i modelit te trajnuar
    model = joblib.load(
        MODEL_DIR / "decision_tree_model.pkl"
    )

    # Transform questionnaire answers
    user = pd.DataFrame([{

        "cooking_time":
            user_data["cooking_time"],

        "busy_days":
            user_data["busy_days"],

        "routine_predictability":
            ROUTINE_MAP[
                user_data["routine_predictability"]
            ],

        "meal_prep_preference":
            MEAL_PREP_MAP[
                user_data["meal_prep_preference"]
            ],

        "cooking_experience":
            EXPERIENCE_MAP[
                user_data["cooking_experience"]
            ]
    }])

    prediction = model.predict(
        user[FEATURES]
    )[0]

    return prediction


if __name__ == "__main__":

    train_decision_tree()

    # Example questionnaire profile
    example_user = {
        "cooking_time": 35,
        "busy_days": 5,
        "routine_predictability":
            "Changes throughout the week",
        "meal_prep_preference":
            "I enjoy preparing meals in advance",
        "cooking_experience":
            "Intermediate"
    }

    result = predict_plan(example_user)

    print("\n--- USER PREDICTION ---")
    print("Recommended plan:", result)  #momenti kur Decision Tree merr të dhënat e përdoruesit, kalon nëpër kushtet e pemës së trajnuar dhe kthen klasën përkatëse.
