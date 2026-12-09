
import numpy as np
import pandas as pd
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import MinMaxScaler

# 1. Dataset
data = {
    "cooking_time": [15, 20, 25, 45, 50, 60],
    "busy_days": [6, 5, 4, 2, 1, 1],
    "plan": [
        "Quick",
        "Quick",
        "Quick",
        "Home Cooking",
        "Home Cooking",
        "Home Cooking"
    ]
}

df = pd.DataFrame(data)

# 2. Features and target
X = df[["cooking_time", "busy_days"]]
y = df["plan"]

# 3. Normalization
scaler = MinMaxScaler()
X_scaled = scaler.fit_transform(X)

# 4. New user
new_user = pd.DataFrame({
    "cooking_time": [35],
    "busy_days": [4]
})

new_user_scaled = scaler.transform(new_user)

# 5. Feature weight configurations
configurations = {
    "Model A": [0.5, 0.5],
    "Model B": [0.8, 0.2],
    "Model C": [0.2, 0.8]
}

# 6. Test every configuration
for name, feature_weights in configurations.items():

    weights = np.array(feature_weights)

    # Apply feature weights
    X_weighted = X_scaled * np.sqrt(weights)

    user_weighted = (
        new_user_scaled * np.sqrt(weights)
    )

    # Create model
    model = KNeighborsClassifier(
        n_neighbors=3,
        metric="euclidean",
        weights="uniform",
        algorithm="brute"
    )

    # Training
    model.fit(X_weighted, y)

    # Prediction
    prediction = model.predict(user_weighted)

    # Nearest neighbors
    distances, indices = model.kneighbors(
        user_weighted
    )

    print("\n-------------------------")
    print(name)
    print("Feature weights:", feature_weights)

    print("\nNearest neighbors:")

    for distance, index in zip(
        distances[0], indices[0]
    ):
        print(
            "User:", index + 1,
            "| Distance:", round(distance, 4),
            "| Plan:", y.iloc[index]
        )

    print("Prediction:", prediction[0])

    print("Classes:", model.classes_)
    print(
        "Probabilities:",
        model.predict_proba(user_weighted)
    )
