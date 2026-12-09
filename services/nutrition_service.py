
import ast
import math


NUTRITION_FIELDS = [
    "energy",
    "total_fat",
    "sugar",
    "sodium",
    "protein",
    "saturated_fat",
    "carbohydrates"
]


def extract_nutrition(value):

    try:

        values = (
            ast.literal_eval(value)
            if isinstance(value, str)
            else value
        )

        if len(values) != 7:
            return {}

        values = [float(v) for v in values]

        if not all(
            math.isfinite(v) and v >= 0
            for v in values
        ):
            return {}

        return dict(
            zip(NUTRITION_FIELDS, values)
        )

    except (ValueError, SyntaxError, TypeError):
        return {}
