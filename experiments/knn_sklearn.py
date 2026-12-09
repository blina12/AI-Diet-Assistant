
import pandas as pd
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import MinMaxScaler

# 1. Create dataset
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

# 2. Separate features and target
X = df[["cooking_time", "busy_days"]]
y = df["plan"]

# 3. Normalize features
scaler = MinMaxScaler()
X_scaled = scaler.fit_transform(X)

# 4. Create KNN model
model = KNeighborsClassifier(
    n_neighbors=3,
    metric="euclidean",
    weights="uniform",
    algorithm="brute"
)

# 5. Train model
model.fit(X_scaled, y)

# 6. New user
new_user = pd.DataFrame({
    "cooking_time": [22],
    "busy_days": [5]
})

# 7. Normalize new user
new_user_scaled = scaler.transform(new_user)

# 8. Prediction
prediction = model.predict(new_user_scaled)

# 9. Find nearest neighbors
distances, indices = model.kneighbors(new_user_scaled)

# 10. Display results
print("Original dataset:")
print(df)

print("\nNormalized dataset:")
print(X_scaled)

print("\nNormalized new user:")
print(new_user_scaled)

print("\nNearest neighbors:")

for distance, index in zip(distances[0], indices[0]):
    print(
        "User:", index + 1,
        "| Distance:", round(distance, 4),
        "| Plan:", y.iloc[index]
    )

print("\nRecommended plan:", prediction[0])

print("\nClass probabilities:")
print(model.classes_)
print(model.predict_proba(new_user_scaled))
