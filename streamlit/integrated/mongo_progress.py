"""Member C's MongoDB progress dashboard, integrated as a section of the main app."""

import os
from datetime import datetime, timezone
from uuid import uuid4

import streamlit as st
from pymongo import MongoClient
from pymongo.errors import PyMongoError


@st.cache_resource
def get_mongo_collection():
    uri = os.getenv("MONGO_URI")
    if not uri:
        raise ValueError("MONGO_URI is missing")
    client = MongoClient(uri, serverSelectionTimeoutMS=10000)
    client.admin.command("ping")
    return client["gym_fitness"]["member_progress"]


def render_member_progress():
    st.header("Member Progress")
    st.caption("View member details and record workout progress.")

    try:
        collection = get_mongo_collection()
        members = list(collection.find({}, {"_id": 0}).sort("member_id", 1))
    except (PyMongoError, ValueError):
        st.error("MongoDB connection failed. Check MONGO_URI and the Atlas network access settings.")
        return

    st.success("Connected to MongoDB")
    st.metric("Total Gym Members", len(members))

    if not members:
        st.info("No members found.")
        return

    member_options = {
        f"{m['member_id']} - {m.get('name', 'Unknown')}": m["member_id"]
        for m in members if "member_id" in m
    }
    if not member_options:
        st.warning("No valid member IDs found.")
        return

    selected_label = st.selectbox(
        "Select a gym member",
        list(member_options),
        key="mongo_member_selection"
    )
    selected_id = member_options[selected_label]

    try:
        member = collection.find_one({"member_id": selected_id}, {"_id": 0})
    except PyMongoError:
        st.error("Could not load the selected member.")
        return

    if not member:
        st.warning("Selected member no longer exists.")
        return

    if st.session_state.pop("mongo_workout_saved", False):
        st.success("Workout added successfully! Kudos updated.")

    st.subheader("Member Information")
    st.write("Member ID:", member["member_id"])
    st.write("Name:", member.get("name", "Unknown"))
    st.write("Join Date:", member.get("join_date", "Not available"))
    st.metric("Kudos", member.get("kudos", 0))

    st.subheader("Workout Logs")
    workouts = member.get("workout_logs") or []

    if workouts:
        st.dataframe(workouts, hide_index=True)
        ratings = [
            w["rating"] for w in workouts
            if isinstance(w.get("rating"), (int, float))
        ]
        if ratings:
            st.metric("Average Workout Rating", f"{sum(ratings) / len(ratings):.2f}")
    else:
        st.info("No workout logs available for this member.")

    st.subheader("Add New Workout")
    with st.form("mongo_workout_form", clear_on_submit=True):
        workout_type = st.selectbox(
            "Workout Type", ["Cardio", "Strength Training", "Yoga", "Other"]
        )
        duration_minutes = st.number_input(
            "Workout Duration (minutes)", min_value=1, max_value=1440,
            value=45, step=1
        )
        rating = st.slider("Workout Rating", min_value=1, max_value=5, value=5)
        review = st.text_area("Workout Review")
        submitted = st.form_submit_button("Save Workout", type="primary")

    if submitted:
        workout = {
            "workout_id": f"W{uuid4().hex}",
            "workout_type": workout_type,
            "duration_minutes": int(duration_minutes),
            "rating": rating,
            "review": review.strip(),
            "created_at": datetime.now(timezone.utc)
        }
        try:
            # One kudos is awarded for each new workout. Update both atomically.
            result = collection.update_one(
                {"member_id": selected_id},
                {"$push": {"workout_logs": workout}, "$inc": {"kudos": 1}}
            )
            if result.modified_count != 1:
                st.warning("No member was updated.")
                return
        except PyMongoError:
            st.error("Could not confirm that the workout was saved. Check the workout list before retrying.")
            return

        st.session_state["mongo_workout_saved"] = True
        st.rerun()
