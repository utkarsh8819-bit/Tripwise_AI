import os
from datetime import datetime, timedelta

import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

from utils.pdf_export import itinerary_to_pdf
from utils.travel_options import compare_travel_options
from utils.weather import get_forecast, forecast_as_text
from utils.budget import estimate_costs, parse_budget
from utils.trip_planner import TripPlanner, TripPreferences


st.set_page_config(
    page_title="TripWise AI",
    page_icon="✈️",
    layout="wide"
)

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key and "GOOGLE_API_KEY" in st.secrets:
    api_key = st.secrets["GOOGLE_API_KEY"]

if not api_key:
    st.error("Gemini API key is missing.")
    st.stop()

planner = TripPlanner(api_key)


# ---------- UI ----------

st.title("✈️ TripWise AI")
st.caption("Your AI-powered personal travel planner")

st.divider()


if "page" not in st.session_state:
    st.session_state.page = "form"

if "preferences" not in st.session_state:
    st.session_state.preferences = None

if "itinerary" not in st.session_state:
    st.session_state.itinerary = None


# =========================================================
# FORM
# =========================================================

if st.session_state.page == "form":

    st.header("🌍 Plan Your Trip")
    st.write("Tell TripWise a few things about your journey.")

    with st.container(border=True):

        col1, col2 = st.columns(2)

        with col1:
            start_location = st.text_input(
                "📍 Starting location",
                placeholder="Bhopal, India"
            )

            destination = st.text_input(
                "🌎 Destination",
                placeholder="Dubai, UAE"
            )

            budget = st.text_input(
                "💰 Total budget (all travellers)",
                placeholder="₹50,000"
            )

            purpose = st.selectbox(
                "🎯 Purpose",
                [
                    "Leisure",
                    "Business",
                    "Adventure",
                    "Cultural",
                    "Relaxation"
                ]
            )

        with col2:
            start_date = st.date_input(
                "📅 Start date",
                min_value=datetime.today()
            )

            duration = st.number_input(
                "🗓️ Duration (days)",
                1,
                30,
                3
            )

            travellers = st.number_input(
                "👥 Number of travellers",
                1,
                20,
                1
            )

            accommodation = st.selectbox(
                "🏨 Accommodation",
                [
                    "Budget",
                    "Mid-range",
                    "Luxury",
                    "Boutique",
                    "Apartment/Airbnb"
                ]
            )

            mobility = st.selectbox(
                "🚶 Mobility",
                [
                    "No special requirements",
                    "Minimal walking",
                    "Wheelchair accessible",
                    "Prefer public transport"
                ]
            )

    st.subheader("🧭 Travel Style")

    travel_style = st.radio(
        "Choose your preferred pace",
        ["Relaxed", "Balanced", "Packed"],
        horizontal=True
    )

    st.caption(
        {
            "Relaxed": "More free time and fewer activities.",
            "Balanced": "A mix of sightseeing and breaks.",
            "Packed": "More activities and efficient sightseeing."
        }[travel_style]
    )

    st.subheader("🍴 Food & Interests")

    col1, col2 = st.columns(2)

    with col1:
        dietary = st.multiselect(
            "Dietary preferences",
            [
                "Vegetarian",
                "Vegan",
                "Halal",
                "Gluten-free",
                "None"
            ]
        )

        cuisines = st.multiselect(
            "Preferred cuisines",
            [
                "Local",
                "Indian",
                "Italian",
                "Japanese",
                "Mexican",
                "Mediterranean"
            ]
        )

    with col2:
        interests = st.multiselect(
            "Interests",
            [
                "History & Culture",
                "Food & Dining",
                "Nature & Outdoors",
                "Shopping",
                "Art & Museums",
                "Nightlife",
                "Local Experiences"
            ]
        )

        amenities = st.multiselect(
            "Hotel amenities",
            [
                "Wi-Fi",
                "Pool",
                "Gym",
                "Restaurant",
                "Room Service"
            ]
        )

    col1, col2 = st.columns(2)

    with col1:
        walking = st.slider(
            "🚶 Walking tolerance (hours/day)",
            0,
            12,
            4
        )

    with col2:
        hidden_gems = st.checkbox(
            "✨ Include hidden gems"
        )

    st.write("")

    if st.button(
        "✨ Generate My Trip",
        type="primary",
        use_container_width=True
    ):

        if not start_location or not destination or not budget:
            st.warning(
                "Please fill in starting location, destination and budget."
            )
            st.stop()

        # Day 1 is the start date, so add (duration - 1) days
        end_date = start_date + timedelta(days=int(duration) - 1)

        preferences = TripPreferences(
            budget=budget,
            duration=int(duration),
            travellers=int(travellers),
            start_date=datetime.combine(
                start_date,
                datetime.min.time()
            ),
            end_date=datetime.combine(
                end_date,
                datetime.min.time()
            ),
            start_location=start_location,
            destination=destination,
            purpose=purpose,
            travel_style=travel_style,
            dietary_preferences=dietary,
            interests=interests,
            mobility_requirements=mobility,
            accommodation_type=accommodation,
            walking_tolerance=f"{walking} hours",
            specific_interests={
                "cuisines": cuisines,
                "amenities": amenities
            },
            hidden_gems_preference=hidden_gems
        )

        st.session_state.preferences = preferences
        st.session_state.itinerary = None
        st.session_state.travel = None
        st.session_state.forecast = None
        st.session_state.costs = None
        st.session_state.page = "result"

        st.rerun()


# =========================================================
# RESULT
# =========================================================

else:

    p = st.session_state.preferences

    st.header("🧳 Your Trip Plan")

    st.caption(
        f"{p.start_location} → {p.destination} • "
        f"{p.duration} days • {p.travellers} traveller(s)"
    )

    # Trip summary
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("📅 Duration", f"{p.duration} days")
    col2.metric("💰 Budget", p.budget)
    col3.metric("🧭 Style", p.travel_style)
    col4.metric("🎯 Purpose", p.purpose)

    st.divider()

    # Weather (fetched once per trip)
    if st.session_state.get("forecast") is None:
        st.session_state.forecast = get_forecast(
            p.destination, p.start_date, p.end_date
        )
        p.weather = forecast_as_text(st.session_state.forecast)

    forecast = st.session_state.forecast
    st.subheader("🌦️ Weather")

    if forecast["days"]:
        st.caption(f"Forecast for {forecast['place']} (data: Open-Meteo)")
        st.table(forecast["days"])
        if len(forecast["days"]) < p.duration:
            st.caption("Later trip dates are not covered by the forecast yet.")
    else:
        st.info(
            "No forecast available. It only covers about the next 16 days, "
            "or the destination was not found."
        )

    st.divider()

    # How to get there
    st.subheader("🚆 How to get there")

    if st.button("Compare travel options", use_container_width=True):
        with st.spinner("Searching for travel options..."):
            st.session_state.travel = compare_travel_options(api_key, p)

    travel = st.session_state.get("travel")

    if travel:
        if travel["error"]:
            st.error(f"Could not fetch travel options: {travel['error']}")
        else:
            st.markdown(travel["text"])
            st.caption(
                "Expected fares only. Actual prices can change, "
                "so confirm before booking."
            )

            if travel["sources"]:
                with st.expander("Sources"):
                    for title, url in travel["sources"]:
                        st.markdown(f"- [{title}]({url})")
            else:
                st.warning("No web sources returned, so treat these figures as guesses.")

            # Google Search suggestions returned with grounded answers
            if travel["suggestions"]:
                components.html(travel["suggestions"], height=80, scrolling=True)

    st.divider()

    # Generate itinerary
    if st.session_state.itinerary is None:

        with st.spinner("✨ Creating your personalized itinerary..."):

            st.session_state.itinerary = (
                planner.generate_itinerary(p)
            )

    st.subheader("🗺️ Itinerary")

    with st.container(border=True):
        st.markdown(st.session_state.itinerary)

    st.write("")

    # Budget check
    st.subheader("💰 Budget check")

    if st.button("Check my budget", use_container_width=True):
        with st.spinner("Estimating costs..."):
            travel_info = st.session_state.get("travel") or {}
            result = estimate_costs(
                planner,
                p,
                st.session_state.itinerary,
                travel_info.get("text", "")
            )
        if result:
            # remember which plan these costs belong to
            st.session_state.costs = (st.session_state.itinerary, result)
        else:
            st.error("Couldn't estimate the costs. Please try again.")

    saved = st.session_state.get("costs")

    if saved and saved[0] == st.session_state.itinerary:
        amounts = saved[1].model_dump()
        total = sum(amounts.values())

        st.table([
            {
                "Category": name.replace("_", " ").capitalize(),
                "Group": f"{value:,.0f}",
                "Per person": f"{value / p.travellers:,.0f}",
            }
            for name, value in amounts.items()
        ])

        limit = parse_budget(p.budget)
        st.write(f"**Estimated total: {total:,.0f}** (budget: {p.budget})")

        if limit is None:
            st.info("Enter the budget as one number to compare it.")
        elif total > limit:
            st.warning(f"Over budget by about {total - limit:,.0f}.")
        else:
            st.success(f"Within budget, with about {limit - total:,.0f} to spare.")

        st.caption("These are AI estimates, not quoted prices.")

    st.write("")

    # Download
    st.download_button(
        "📥 Download PDF",
        itinerary_to_pdf(st.session_state.itinerary, p.destination),
        file_name=f"TripWise_{p.destination.replace(' ', '_')}.pdf",
        mime="application/pdf",
        use_container_width=True
    )

    st.write("")

    # Actions
    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "🔄 Plan Another Trip",
            use_container_width=True
        ):
            st.session_state.page = "form"
            st.session_state.preferences = None
            st.session_state.itinerary = None
            st.rerun()

    with col2:
        if st.button(
            "✨ Refine Itinerary",
            use_container_width=True
        ):
            st.session_state.show_refine = True

    if st.session_state.get("show_refine", False):

        feedback = st.text_area(
            "What would you like to change?",
            placeholder=(
                "Example: Add more outdoor activities "
                "and reduce expensive restaurants."
            )
        )

        if st.button("Update Trip"):

            if feedback.strip():

                with st.spinner("Updating your itinerary..."):

                    updated = planner.refine_suggestions(
                        p,
                        st.session_state.itinerary,
                        feedback
                    )

                if updated:
                    st.session_state.itinerary = updated
                    st.session_state.show_refine = False
                    st.rerun()
                else:
                    st.error(
                        "Couldn't update the trip. "
                        "Your current plan is unchanged."
                    )

            else:
                st.warning("Please enter your feedback.")

    with st.expander("💡 Travel Tips"):

        st.markdown(
            """
            - Check local weather before travelling.
            - Confirm attraction opening hours.
            - Keep some flexible time in your schedule.
            - Carry required travel documents.
            - Use local transportation where practical.
            """
        )

st.divider()

st.caption(
    "TripWise AI • Personalized travel planning with Gemini"
)