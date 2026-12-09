
import time
import pandas as pd

from pathlib import Path

from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import MinMaxScaler
from sklearn.pipeline import make_pipeline

from sklearn.model_selection import train_test_split

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)


BASE_DIR = Path(__file__).resolve().parent.parent

FEATURES = [
    "cooking_time",
    "busy_days",
    "routine_predictability",
    "meal_prep_preference",
    "cooking_experience"
]


df = pd.read_csv(
    BASE_DIR / "data" / "user_profiles.csv"
)

X = df[FEATURES]
y = df["plan"]

X_train, X_test, y_train, y_test = (
    train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )
)

print("\n--- DATASET ---")
print("Total profiles:", len(df))
print("Training:", len(X_train))
print("Testing:", len(X_test))

print("\n--- INPUT FEATURE MATRIX ---")
print(X.head(10).to_string(index=False))


models = {
    "Decision Tree": DecisionTreeClassifier(
        criterion="gini",
        max_depth=10,
        random_state=42
    ),

    "KNN (K=3)": make_pipeline(
        MinMaxScaler(),
        KNeighborsClassifier(
            n_neighbors=3,
            metric="euclidean",
            algorithm="brute"
        )
    ),

    "KNN (K=5)": make_pipeline(
        MinMaxScaler(),
        KNeighborsClassifier(
            n_neighbors=5,
            metric="euclidean",
            algorithm="brute"
        )
    ),

    "KNN (K=7)": make_pipeline(
        MinMaxScaler(),
        KNeighborsClassifier(
            n_neighbors=7,
            metric="euclidean",
            algorithm="brute"
        )
    )
}


results = []

classes = sorted(y.unique())

for name, model in models.items():

    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)

    start = time.perf_counter()

    model.fit(X_train, y_train)

    training_time = time.perf_counter() - start

    start = time.perf_counter()

    predictions = model.predict(X_test)

    prediction_time = time.perf_counter() - start

    accuracy = accuracy_score(
        y_test,
        predictions
    )

    precision = precision_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    recall = recall_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    f1 = f1_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    cm = confusion_matrix(
        y_test,
        predictions,
        labels=classes
    )

    print("\n--- CONFUSION MATRIX ---")

    print(
        pd.DataFrame(
            cm,
            index=classes,
            columns=classes
        ).to_string()
    )

    print("\nAccuracy:", accuracy)
    print("Precision:", precision)
    print("Recall:", recall)
    print("F1 Score:", f1)

    results.append({
        "Algorithm": name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1 Score": f1,
        "Training (s)": training_time,
        "Prediction (s)": prediction_time
    })


comparison = pd.DataFrame(results)

print("\n" + "=" * 80)
print("FINAL ALGORITHM COMPARISON")
print("=" * 80)

print(
    comparison.round(6).to_string(index=False)
)

comparison.to_csv(
    BASE_DIR / "algorithm_comparison.csv",
    index=False
)

print("\nComparison saved successfully!")
