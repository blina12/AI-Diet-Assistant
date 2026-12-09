
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics.pairwise import euclidean_distances


# Dataset
X = np.array([
    [15, 6],
    [20, 5],
    [25, 4],
    [45, 2],
    [50, 1],
    [60, 1]
])

y = np.array([
    "Quick",
    "Quick",
    "Quick",
    "Home Cooking",
    "Home Cooking",
    "Home Cooking"
])

columns = [
    "Cooking Time",
    "Busy Days"
]

labels = [
    f"User {i + 1}"
    for i in range(len(X))
]

print("\n--- ORIGINAL DATASET ---")

original_df = pd.DataFrame(
    X,
    columns=columns,
    index=labels
)

original_df["Class"] = y

print(original_df.to_string())


# Normalization
scaler = MinMaxScaler()
X_scaled = scaler.fit_transform(X)

print("\n--- NORMALIZED FEATURE MATRIX ---")

normalized_df = pd.DataFrame(
    X_scaled,
    columns=columns,
    index=labels
)

print(
    normalized_df.round(4).to_string()
)


# New user
new_user = np.array([[40, 5]])
new_user_scaled = scaler.transform(new_user)

print("\n--- NEW USER ---")
print("Original:", new_user)
print("Normalized:", new_user_scaled.round(4))


# Euclidean Distance Matrix before normalization
print("\n--- ORIGINAL DISTANCE MATRIX ---")

original_distances = euclidean_distances(X)

print(
    pd.DataFrame(
        original_distances,
        index=labels,
        columns=labels
    ).round(4).to_string()
)


# Euclidean Distance Matrix after normalization
print("\n--- NORMALIZED DISTANCE MATRIX ---")

normalized_distances = euclidean_distances(
    X_scaled
)

print(
    pd.DataFrame(
        normalized_distances,
        index=labels,
        columns=labels
    ).round(4).to_string()
)


# Compare distances before and after normalization
print("\n--- DISTANCES FROM NEW USER ---")

raw_distances = euclidean_distances(
    new_user, X
)[0]

scaled_distances = euclidean_distances(
    new_user_scaled, X_scaled
)[0]

distance_comparison = pd.DataFrame({
    "User": labels,
    "Class": y,
    "Original Distance": raw_distances,
    "Normalized Distance": scaled_distances
})

print(
    distance_comparison.round(4).to_string(index=False)
)


# Compare predictions before and after normalization
print("\n--- NORMALIZATION COMPARISON ---")

raw_model = KNeighborsClassifier(
    n_neighbors=3,
    metric="euclidean",
    algorithm="brute"
)

raw_model.fit(X, y)

scaled_model = KNeighborsClassifier(
    n_neighbors=3,
    metric="euclidean",
    algorithm="brute"
)

scaled_model.fit(X_scaled, y)

print(
    "Without normalization:",
    raw_model.predict(new_user)[0]
)

print(
    "With normalization:",
    scaled_model.predict(new_user_scaled)[0]
)


# Compare different K values
print("\n--- K VALUE COMPARISON ---")

k_results = []

for k in [1, 3, 5]:

    model = KNeighborsClassifier(
        n_neighbors=k,
        metric="euclidean",
        algorithm="brute"
    )

    model.fit(X_scaled, y)

    prediction = model.predict(
        new_user_scaled
    )[0]

    distances, indices = model.kneighbors(
        new_user_scaled
    )

    k_results.append({
        "K": k,
        "Prediction": prediction,
        "Mean Distance": distances.mean(),
        "Neighbors": ", ".join(
            labels[i] for i in indices[0]
        )
    })

print(
    pd.DataFrame(k_results)
    .round(4)
    .to_string(index=False)
)


# Compare weighted and unweighted features
print("\n--- FEATURE WEIGHTING COMPARISON ---")

feature_results = []

for cooking_weight, busy_weight in [
    (0.5, 0.5),
    (0.8, 0.2),
    (0.2, 0.8)
]:

    feature_weights = np.array([
        cooking_weight,
        busy_weight
    ])

    X_weighted = (
        X_scaled * np.sqrt(feature_weights)
    )

    user_weighted = (
        new_user_scaled * np.sqrt(feature_weights)
    )

    weighted_distances = euclidean_distances(
        user_weighted,
        X_weighted
    )[0]

    model = KNeighborsClassifier(
        n_neighbors=3,
        metric="euclidean",
        algorithm="brute"
    )

    model.fit(X_weighted, y)

    prediction = model.predict(
        user_weighted
    )[0]

    print(
        f"\nCooking weight: {cooking_weight}, "
        f"Busy days weight: {busy_weight}"
    )

    weighted_table = pd.DataFrame({
        "User": labels,
        "Class": y,
        "Weighted Distance": weighted_distances
    })

    print(
        weighted_table
        .sort_values("Weighted Distance")
        .round(4)
        .to_string(index=False)
    )

    feature_results.append({
        "Cooking Weight": cooking_weight,
        "Busy Days Weight": busy_weight,
        "Prediction": prediction
    })

print("\n--- WEIGHTED KNN RESULTS ---")

print(
    pd.DataFrame(feature_results)
    .to_string(index=False)
)


results = []

# Test feature weights from 0% to 100%
for weight in np.linspace(0, 1, 21):

    feature_weights = np.array([
        weight,
        1 - weight
    ])

    X_weighted = (
        X_scaled * np.sqrt(feature_weights)
    )

    user_weighted = (
        new_user_scaled * np.sqrt(feature_weights)
    )

    model = KNeighborsClassifier(
        n_neighbors=3,
        metric="euclidean",
        algorithm="brute"
    )

    model.fit(X_weighted, y)

    prediction = model.predict(user_weighted)[0]

    probabilities = model.predict_proba(
        user_weighted
    )[0]

    quick_index = list(model.classes_).index("Quick")

    quick_probability = probabilities[quick_index]

    results.append({
        "cooking_weight": weight,
        "busy_days_weight": 1 - weight,
        "prediction": prediction,
        "quick_probability": quick_probability
    })


# Results table
df_results = pd.DataFrame(results)

print("\n--- FULL SENSITIVITY ANALYSIS ---")

print(
    df_results.round(4).to_string(index=False)
)


# Save experiment
df_results.to_csv(
    "sensitivity_results.csv",
    index=False
)


# Visualization
plt.figure(figsize=(10, 5))

plt.plot(
    df_results["cooking_weight"],
    df_results["quick_probability"],
    marker="o",
    label="Quick"
)

plt.plot(
    df_results["cooking_weight"],
    1 - df_results["quick_probability"],
    marker="s",
    label="Home Cooking"
)

plt.xlabel("Cooking Time Feature Weight")
plt.ylabel("Class Vote Proportion")
plt.title("KNN Sensitivity Analysis")

plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig("knn_sensitivity.png")

plt.show()
