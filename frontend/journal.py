
import streamlit as st

from datetime import date

from services.journal_service import (
    save_journal,
    get_user_history,
    delete_journal
)


def show_daily_journal(user_id):

    st.header("Daily Journal")

    st.caption(
        "Share your daily routine, preferences "
        "and changes in your schedule."
    )

    selected_date = st.date_input(
        "Select Date",
        value=date.today(),
        max_value=date.today()
    )

    with st.form("daily_journal_form"):

        routine_notes = st.text_area(
            "Daily Routine",
            placeholder="How was your day?"
        )

        recipe_feedback = st.text_area(
            "Recipe Feedback",
            placeholder="Which recipes did you like? "
                        "What would you change?"
        )

        activity_status = st.selectbox(
            "Activity Status",
            [
                "My plans stayed the same",
                "My plans changed",
                "I preferred to rest",
                "No activity planned"
            ]
        )

        activity_notes = st.text_area(
            "Activity and Schedule Notes",
            placeholder="Any changes in your daily schedule?"
        )

        hydration_notes = st.text_area(
            "Hydration Reminder Feedback",
            placeholder="Were the reminders helpful?"
        )

        submitted = st.form_submit_button(
            "Save Daily Journal",
            use_container_width=True
        )

        if submitted:

            save_journal(
                user_id=user_id,
                date=selected_date.isoformat(),
                routine_notes=routine_notes,
                activity_status=activity_status,
                activity_notes=activity_notes,
                hydration_notes=hydration_notes,
                recipe_feedback=recipe_feedback
            )

            st.success(
                "Daily journal saved successfully!"
            )


def show_user_history(user_id):

    st.header("User History")

    history = get_user_history(user_id)

    if not history:

        st.info("No journal entries yet.")
        return

    st.metric(
        "Total Journal Entries",
        len(history)
    )

    for entry in history:

        with st.expander(entry["date"]):

            st.markdown("**Daily Routine**")
            st.write(entry["meal_notes"] or "No notes")

            st.markdown("**Recipe Feedback**")
            st.write(entry["recipe_feedback"] or "No feedback")

            st.markdown("**Activity Status**")
            st.write(entry["activity_status"])

            st.markdown("**Activity Notes**")
            st.write(entry["activity_notes"] or "No notes")

            st.markdown("**Hydration Feedback**")
            st.write(entry["hydration_notes"] or "No feedback")

            if st.button(
                "Delete Entry",
                key=f"delete_{entry['journal_id']}"
            ):

                delete_journal(
                    user_id,
                    entry["date"]
                )

                st.rerun()
