
import math
from collections import Counter

# Training dataset
dataset = [
    ([15, 6], "Quick"),
    ([20, 5], "Quick"),
    ([25, 4], "Quick"),
    ([45, 2], "Home Cooking"),
    ([50, 1], "Home Cooking"),
    ([60, 1], "Home Cooking")
]

# Find minimum and maximum values
min_values = [
    min(features[i] for features, label in dataset)
    for i in range(2)
]

max_values = [
    max(features[i] for features, label in dataset)
    for i in range(2)
]

# Min-Max Normalization
def normalize(features):
    normalized = []

    for i in range(len(features)):
        minimum = min_values[i]
        maximum = max_values[i]

        if maximum == minimum:
            value = 0
        else:
            value = (features[i] - minimum) / (maximum - minimum)

        normalized.append(value)

    return normalized


# Euclidean Distance
def euclidean_distance(x, y):
    total = 0

    for i in range(len(x)):
        total += (x[i] - y[i]) ** 2

    return math.sqrt(total)


# KNN Algorithm
def knn_predict(dataset, new_user, k):
    distances = []

    for features, label in dataset:
        distance = euclidean_distance(new_user, features)
        distances.append((distance, label))

    distances.sort(key=lambda item: item[0])

    nearest = distances[:k]

    labels = [label for distance, label in nearest]

    prediction = Counter(labels).most_common(1)[0][0]

    print("\nNearest neighbors:")

    for distance, label in nearest:
        print(round(distance, 4), label)

    return prediction


# Normalize training dataset
normalized_dataset = [
    (normalize(features), label)
    for features, label in dataset
]

# New user
new_user = [35,2]

# Normalize new user
normalized_user = normalize(new_user)

# Number of neighbors
k = 3

print("Minimum values:", min_values)
print("Maximum values:", max_values)

print("\nNormalized dataset:")

for features, label in normalized_dataset:
    print([round(x, 4) for x in features], label)

print("\nOriginal user:", new_user)
print("Normalized user:", normalized_user)

result = knn_predict(
    normalized_dataset,
    normalized_user,
    k
)

print("\nRecommended plan:", result)
