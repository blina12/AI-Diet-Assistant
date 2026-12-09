
import streamlit as st


DAYS = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]


def save_answer(key):

    st.session_state.answers[key] = st.session_state[key]


def show_questionnaire():

    if "step" not in st.session_state:
        st.session_state.step = 1

    if "answers" not in st.session_state:
        st.session_state.answers = {}

    answers = st.session_state.answers

    def field(key, widget, label, **kwargs):

        if key not in st.session_state and key in answers:
            st.session_state[key] = answers[key]

        result = widget(
            label,
            key=key,
            on_change=save_answer,
            args=(key,),
            **kwargs
        )

        answers[key] = result

        return result

    step = st.session_state.step

    stages = [
        "Personal Profile",
        "Nutrition",
        "Weekly Schedule",
        "Activity & Hydration",
        "Preferences"
    ]

    st.progress(step / len(stages))

    st.caption(f"STEP {step} OF {len(stages)}")

    cols = st.columns(5)

    for i, stage in enumerate(stages):

        with cols[i]:

            if i + 1 == step:
                st.markdown(f"**🟢 {stage}**")

            elif i + 1 < step:
                st.markdown(f"✓ {stage}")

            else:
                st.caption(stage)

    st.divider()

    # STEP 1 - PERSONAL PROFILE

    if step == 1:

        st.header("Personal Profile")

        st.write(
            "Create a profile that reflects your lifestyle."
        )

        with st.container(border=True):

            field(
                "name",
                st.text_input,
                "First name (optional)"
            )

            col1, col2 = st.columns(2)

            with col1:

                field(
                    "age_group",
                    st.selectbox,
                    "Age group",
                    options=[
                        "Under 18",
                        "18–24",
                        "25–39",
                        "40–59",
                        "60+",
                        "Prefer not to say"
                    ]
                )

            with col2:

                field(
                    "gender",
                    st.selectbox,
                    "Gender (optional)",
                    options=[
                        "Prefer not to say",
                        "Female",
                        "Male",
                        "Other"
                    ]
                )

            field(
                "occupation",
                st.selectbox,
                "What best describes your daily life?",
                options=[
                    "Student",
                    "Working full-time",
                    "Working part-time",
                    "Working from home",
                    "Other"
                ]
            )

            field(
                "household_size",
                st.number_input,
                "How many people do you cook for?",
                min_value=1,
                max_value=8,
                value=1
            )

        with st.container(border=True):

            st.subheader("Nutrition Goals")

            field(
                "goal",
                st.radio,
                "What would you like to achieve?",
                options=[
                    "Balanced nutrition",
                    "More varied meals",
                    "Regular eating routine",
                    "Better meal organization",
                    "Professional nutrition support"
                ]
            )

            if answers["goal"] == "Professional nutrition support":

                st.info(
                    "Individual weight-related or medical "
                    "nutrition goals should be discussed "
                    "with a qualified dietitian."
                )

    # STEP 2 - NUTRITION

    elif step == 2:

        st.header("Nutrition & Food Preferences")

        with st.container(border=True):

            field(
                "food_preference",
                st.selectbox,
                "Food preferences",
                options=[
                    "No specific preference",
                    "Vegetarian",
                    "Vegan",
                    "Pescatarian"
                ]
            )

            field(
                "favorite_cuisines",
                st.multiselect,
                "Favorite cuisines",
                options=[
                    "Mediterranean",
                    "Italian",
                    "Balkan",
                    "Asian",
                    "Mexican",
                    "Indian",
                    "Middle Eastern",
                    "American",
                    "International"
                ]
            )

            col1, col2 = st.columns(2)

            with col1:

                field(
                    "favorite_foods",
                    st.text_area,
                    "Favorite ingredients",
                    placeholder="Chicken, rice, tomatoes..."
                )

            with col2:

                field(
                    "disliked_foods",
                    st.text_area,
                    "Ingredients you dislike",
                    placeholder="Mushrooms, olives..."
                )

            field(
                "allergies",
                st.text_input,
                "Known food allergies (optional)"
            )

            st.caption(
                "Recipe data cannot guarantee allergen safety."
            )

        with st.container(border=True):

            field(
                "recipe_variety",
                st.radio,
                "How much variety do you prefer?",
                options=[
                    "Mostly familiar favorites",
                    "A mix of familiar and new recipes",
                    "I love discovering new dishes"
                ]
            )

    # STEP 3 - WEEKLY SCHEDULE

    
    elif step == 3:

        st.header("Your Weekly Schedule")

        st.write(
            "Tell us about your availability for each day."
        )

        busy_days = 0
        weekly_schedule = {}

        for day in DAYS:

            with st.container(border=True):

                st.markdown(f"**{day}**")

                col1, col2 = st.columns(2)

                with col1:

                    availability = field(
                        f"{day}_availability",
                        st.selectbox,
                        "Availability",
                        options=[
                            "Free day",
                            "Regular day",
                            "Busy day",
                            "Very busy day"
                        ]
                    )

                with col2:

                    event = field(
                        f"{day}_event",
                        st.text_input,
                        "Plans or commitments",
                        placeholder="Exam, work, travel..."
                    )

                free_time = field(
                    f"{day}_free_time",
                    st.selectbox,
                    "Available leisure time (minutes)",
                    options=[0, 15, 30, 45, 60]
                )

                st.caption(
                    "Free time for hobbies, recreation or rest."
                )

                if availability in [
                    "Busy day", "Very busy day"
                ]:
                    busy_days += 1

                weekly_schedule[day] = {
                    "availability": availability,
                    "event": event,
                    "free_time_minutes": free_time
                }

        answers["busy_days"] = busy_days
        answers["weekly_schedule"] = weekly_schedule

        with st.container(border=True):

            field(
                "routine_predictability",
                st.selectbox,
                "How predictable is your routine?",
                options=[
                    "Mostly consistent",
                    "Changes throughout the week",
                    "Very unpredictable"
                ]
            )

            field(
                "cooking_time",
                st.slider,
                "Available cooking time",
                min_value=10,
                max_value=90,
                value=30,
                step=5,
                format="%d min"
            )

            field(
                "weekly_description",
                st.text_area,
                "Additional information about your week"
            )

    # STEP 4 - ACTIVITY AND HYDRATION

    elif step == 4:

        st.header("Activity & Hydration")

        with st.container(border=True):

            st.subheader("Activity Preferences")

            field(
                "activity_preference",
                st.multiselect,
                "Which activities do you enjoy?",
                options=[
                    "Walking outdoors",
                    "Running",
                    "Cycling",
                    "Dancing",
                    "Swimming",
                    "Recreational sports",
                    "Stretching",
                    "Rest and relaxation"
                ]
            )

            field(
                "activity_days",
                st.multiselect,
                "Which days are usually convenient?",
                options=DAYS
            )

            field(
                "activity_notes",
                st.text_area,
                "Additional preferences or limitations"
            )

        with st.container(border=True):

            st.subheader("Hydration Preferences")

            field(
                "hydration_reminders",
                st.radio,
                "Would you like water reminders?",
                options=["Yes", "No"]
            )

            field(
                "hydration_routine",
                st.selectbox,
                "How often do you remember to drink water?",
                options=[
                    "Regularly",
                    "Sometimes",
                    "I often forget"
                ]
            )

    # STEP 5 - FINAL PREFERENCES

    elif step == 5:

        st.header("Personalize Your Experience")

        with st.container(border=True):

            field(
                "cooking_experience",
                st.selectbox,
                "Cooking experience",
                options=[
                    "Beginner",
                    "Intermediate",
                    "Advanced"
                ]
            )

            field(
                "meal_prep_preference",
                st.radio,
                "How do you prefer to prepare meals?",
                options=[
                    "I prefer freshly prepared meals",
                    "Sometimes, depending on my schedule",
                    "I enjoy preparing meals in advance"
                ]
            )

            field(
                "food_budget",
                st.radio,
                "Preferred grocery budget",
                options=[
                    "Budget-friendly",
                    "Moderate",
                    "Flexible"
                ]
            )

            field(
                "additional_preferences",
                st.text_area,
                "Anything else we should know?"
            )

        with st.container(border=True):

            st.subheader("Daily Journal")

            field(
                "enable_journal",
                st.checkbox,
                "Enable my daily lifestyle journal",
                value=True
            )

            st.caption(
                "Record changes in meals, activities "
                "and your daily routine."
            )

    # NAVIGATION

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        if step > 1:

            if st.button(
                "← Back",
                use_container_width=True
            ):

                st.session_state.step -= 1
                st.rerun()

    with col2:

        if step < len(stages):

            if st.button(
                "Continue →",
                type="primary",
                use_container_width=True
            ):

                st.session_state.step += 1
                st.rerun()

        else:

            if st.button(
                "Generate My Weekly Plan",
                type="primary",
                use_container_width=True
            ):

                return dict(answers)

    return None
