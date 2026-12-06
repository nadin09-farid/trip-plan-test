"""A simple test screen for the Trip Planning engine.

It does NOT contain any planning logic. It only sends the form to the FastAPI
backend and shows the answer, exactly like the Flutter app will later.

Start the API first, then:  streamlit run streamlit_app.py
"""
import os
from datetime import time

import pandas as pd
import requests
import streamlit as st

from map_links import directions_url, embed_url

st.set_page_config(page_title="KEMET Trip Planner", page_icon="🧭", layout="wide")
st.title("KEMET Trip Planner")
st.caption("Test screen for the Trip Planning engine. It talks to the FastAPI backend.")

INTERESTS = ["history", "pharaonic", "islamic", "culture", "markets", "architecture",
             "museum", "temples", "christian", "views", "food", "gardens"]

# ---------- the form (left side) ----------
with st.sidebar:
    st.header("Your trip")
    api_url = st.text_input("API address", "http://localhost:8000")
    maps_key = st.text_input(
        "Google Maps API key (optional)",
        value=os.getenv("GOOGLE_MAPS_API_KEY", ""),
        type="password",
        help="Needs the Maps Embed API enabled. Without a key you still get an 'Open in Google Maps' button.",
    )
    city = st.selectbox("City", ["Cairo", "Luxor"])
    days = st.slider("Days", 1, 7, 2)
    budget = st.number_input("Ticket budget (EGP)", min_value=0, value=1200, step=100)
    interests = st.multiselect("Interests", INTERESTS, default=["history"])
    left, right = st.columns(2)
    day_start = left.time_input("Day starts", value=time(9, 0))
    day_end = right.time_input("Day ends", value=time(19, 0))
    max_per_day = st.slider("Max places per day", 1, 8, 4)
    generate = st.button("Generate trip", type="primary", width="stretch")

# ---------- send the request ----------
if generate:
    payload = {
        "city": city,
        "days": days,
        "budget_egp": int(budget),
        "interests": interests,
        "day_start": day_start.strftime("%H:%M"),
        "day_end": day_end.strftime("%H:%M"),
        "max_places_per_day": max_per_day,
    }
    st.session_state.pop("plan", None)
    with st.spinner("Planning your trip..."):
        try:
            response = requests.post(f"{api_url.rstrip('/')}/trips/generate", json=payload, timeout=30)
        except requests.exceptions.ConnectionError:
            st.error("Cannot reach the API. Start it in another terminal with: "
                     "uvicorn app.main:app --reload")
        else:
            if response.status_code == 200:
                st.session_state["plan"] = response.json()
            else:
                st.error(f"The API did not accept the request (code {response.status_code}).")
                st.json(response.json())

# ---------- show the answer ----------
plan = st.session_state.get("plan")
if plan is None:
    st.info("Choose your trip on the left, then press **Generate trip**.")
elif not plan["days"]:
    st.warning("No plan could be made. Try a bigger budget, more days, or another city.")
else:
    c1, c2, c3 = st.columns(3)
    c1.metric("Days", len(plan["days"]))
    c2.metric("Places", sum(len(d["stops"]) for d in plan["days"]))
    c3.metric("Tickets", f"{plan['total_cost_egp']} EGP")

    tabs = st.tabs([f"Day {d['day']}" for d in plan["days"]])
    for tab, day in zip(tabs, plan["days"]):
        with tab:
            st.write(f"Driving: **{day['total_travel_minutes']} min**  |  "
                     f"Tickets: **{day['total_cost_egp']} EGP**")
            df = pd.DataFrame(day["stops"])
            table = df[["order", "arrive", "leave", "name",
                        "travel_minutes_from_previous", "ticket_price_egp"]]
            table.columns = ["#", "Arrive", "Leave", "Place", "Drive (min)", "Ticket (EGP)"]
            st.dataframe(table, hide_index=True, width="stretch")
            if maps_key:
                st.iframe(embed_url(day["stops"], maps_key), height=420)  # Google Maps inside the page
            else:
                st.map(df[["lat", "lon"]])  # simple built-in map when there is no key
                st.caption("Add a Google Maps API key in the sidebar to see Google Maps here.")
            st.link_button("Open this day in Google Maps", directions_url(day["stops"]))

    if plan["skipped"]:
        st.caption("Not scheduled: " + ", ".join(plan["skipped"]))
