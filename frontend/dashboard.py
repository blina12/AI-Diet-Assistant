
import streamlit as st
import ast


def show_recipe(recipe):

    with st.container(border=True):

        st.subheader(recipe["name"].title())

        st.caption(
            f"Cooking time: {recipe['minutes']} minutes"
        )

        # Ingredients
        with st.expander("Ingredients"):

            for ingredient in recipe["ingredients"]:
                st.write(f"- {ingredient}")

        # Nutrition Information
        with st.expander("Nutrition Information"):

            nutrition = recipe.get(
                "nutrition_details", {}
            )

            if nutrition:

                st.write(
                    "Nutrition data source: Food.com"
                )

                st.caption(
                    "The original dataset uses different "
                    "nutrition units. Verified gram values "
                    "require additional nutrition data."
                )

            else:

                st.info(
                    "Nutrition information unavailable."
                )

        # Cooking Instructions
        with st.expander("Cooking Instructions"):

            try:

                steps = recipe["steps"]

                if isinstance(steps, str):
                    steps = ast.literal_eval(steps)

                for i, step in enumerate(steps, 1):
                    st.write(f"{i}. {step}")

            except (ValueError, SyntaxError, TypeError):

                st.info(
                    "Instructions unavailable."
                )


def show_dashboard(result):

    st.header("Your Weekly Plan")

    st.subheader(result["plan_type"])

    st.write(result["description"])

    if result.get("message"):
        st.info(result["message"])

    weekly_plan = result["weekly_plan"]

    days = list(weekly_plan.keys())

    tabs = st.tabs(days)

    for day, tab in zip(days, tabs):

        with tab:

            details = weekly_plan[day]

            st.header(day)

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Schedule",
                    details["availability"]
                )

            with col2:

                st.metric(
                    "Commitments",
                    details["event"] or "None"
                )

            st.divider()

            # Daily Meals
            st.subheader("Daily Meals")

            st.caption(
                "Flexible meal suggestions based "
                "on your preferences and schedule."
            )

            if not details["recipe_options"]:

                st.info(
                    "No matching recipes available."
                )

            for recipe in details["recipe_options"]:

                meal_type = recipe.get(
                    "meal_type", "Recipe"
                )

                st.markdown(f"### {meal_type}")

                if recipe.get("unavailable"):

                    st.info(
                        "No matching recipe found. "
                        "You can choose another meal."
                    )

                else:

                    show_recipe(recipe)

            st.divider()

            
            # Daily Activity
            with st.container(border=True):

                st.subheader("Daily Activity")

                col1, col2 = st.columns(2)

                with col1:

                    st.caption("Suggested activity")

                    st.write(details["activity"])

                with col2:

                    free_time = details.get(
                        "free_time_minutes"
                    )

                    st.metric(
                        "Available leisure time",
                        f"{free_time} min"
                        if free_time is not None
                        else "Not specified"
                    )

                st.caption(
                    "Choose how to spend your free time. "
                    "Activities and rest are optional."
                )

            # Hydration
            with st.container(border=True):

                st.subheader("Hydration")

                if details["hydration"]:

                    for reminder in details["hydration"]:
                        st.write(f"- {reminder}")

                else:

                    st.caption(
                        "Hydration reminders disabled."
                    )

    st.caption(
        "Always verify recipe ingredients "
        "and dietary suitability independently."
    )
