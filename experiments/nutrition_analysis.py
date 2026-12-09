
import pandas as pd
import ast

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

df = pd.read_csv(
    BASE_DIR / "data" / "recipes_cleaned.csv"
)

print("--- NUTRITION DATA ---")

print("Total recipes:", len(df))

print(
    "Missing nutrition values:",
    df["nutrition"].isna().sum()
)

nutrition = df["nutrition"].apply(
    ast.literal_eval
)

print("\nNutrition vector lengths:")

print(
    nutrition.apply(len).value_counts()
)

print("\nAvailable recipe columns:")

print(df.columns.tolist())
