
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

    # Sort distances
    distances.sort(key=lambda item: item[0])

    # Select K nearest neighbors
    nearest = distances[:k]

    # Extract labels
    labels = [label for distance, label in nearest]

    # Majority voting
    prediction = Counter(labels).most_common(1)[0][0]

    print("Nearest neighbors:", nearest)

    return prediction


# New user
     new_user = [35, 2]

# Number of neighbors
     k = 3

    result = knn_predict(dataset, new_user, k)

   print("Recommended plan:", result)
