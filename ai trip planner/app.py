
import os
import streamlit as st
import requests
from dotenv import load_dotenv
from groq import Groq

# -------------------- CONFIGURATION --------------------
load_dotenv()

st.set_page_config(
    page_title="SRA TRAVELS  | Smart Trip Planner",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------- LOAD CSS --------------------
def load_css():
    css_path = os.path.join(os.path.dirname(__file__), "style.css")
    try:
        with open(css_path, "r", encoding="utf-8") as file:
            st.markdown(f"<style>{file.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        st.warning("style.css file nahi mili. Project folder mein style.css banao.")

load_css()

# -------------------- HELPERS --------------------
def get_groq_client():
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        return None
    return Groq(api_key=api_key)


def ask_groq(prompt: str) -> str:
    client = get_groq_client()
    if client is None:
        return (
            "GROQ_API_KEY missing hai. Project folder ki .env file mein "
            "apni Groq API key add karo, phir app restart karo."
        )

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are Voyara, a helpful travel-planning assistant. "
                        "Give practical, clearly structured answers. "
                        "Use the user's currency and units. Separate estimated "
                        "costs from verified facts. Never claim that you checked "
                        "live prices, availability, bookings, weather, or schedules "
                        "unless a connected tool actually verified them. "
                        "Mention when prices and details need confirmation."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.6,
            max_tokens=3500,
        )
        return response.choices[0].message.content or "AI se response nahi mila."
    except Exception as exc:
        return (
            "Groq API request fail ho gayi.\n\n"
            f"Details: {exc}\n\n"
            "API key, internet connection aur Groq account/model access check karo."
        )


def money(amount):
    return f"₹{amount:,.0f}"


def make_prompt(destination, origin, days, travellers, budget, travel_style,
                interests, transport, accommodation, start_date, extra):
    return f"""
Create a practical trip plan with the following details.

Starting city: {origin}
Destination: {destination}
Trip duration: {days} days
Travellers: {travellers}
Total budget for all travellers: ₹{budget:,.0f}
Travel style: {travel_style}
Interests: {", ".join(interests) if interests else "General sightseeing"}
Preferred transport: {transport}
Accommodation preference: {accommodation}
Planned start date: {start_date or "Not specified"}
Additional requests: {extra or "None"}

Please include:
1. A short trip overview.
2. A day-by-day itinerary with morning, afternoon and evening activities.
3. Estimated expense breakdown in INR for transport, stay, food, activities
   and local travel. Keep the total near the given budget where realistic.
4. Suggested areas or types of accommodation, without inventing confirmed
   hotel bookings or claiming live availability.
5. Local food and transport tips.
6. Packing checklist and useful safety tips.
7. Practical alternatives if the budget is too low.

Clearly label prices as estimates, state assumptions, and tell the user to
verify opening hours, ticket prices, transport schedules and availability.
Use clear headings and concise bullet points.
"""


# -------------------- SIDEBAR --------------------
with st.sidebar:
    st.markdown(
        '<div class="brand-mark">✈️ <span>SRA TRAVELLS</span></div>',
        unsafe_allow_html=True,
    )
    st.caption("YOUR AI-POWERED TRAVEL COMPANION")
    st.divider()

    st.markdown("### 🧭 Plan your journey")

    origin = st.text_input("Starting city", placeholder="e.g. Lucknow")
    destination = st.text_input("Destination", placeholder="e.g. Manali")

    col_a, col_b = st.columns(2)
    with col_a:
        days = st.number_input("Days", min_value=1, max_value=30, value=4)
    with col_b:
        travellers = st.number_input(
            "Travellers", min_value=1, max_value=20, value=2
        )

    budget = st.number_input(
        "Total budget (₹)",
        min_value=1000,
        max_value=10000000,
        value=25000,
        step=1000,
    )

    start_date = st.date_input(
        "Trip start date",
        value=None,
    )

    travel_style = st.selectbox(
        "Travel style",
        [
            "Balanced",
            "Budget backpacking",
            "Comfort and relaxation",
            "Luxury",
            "Adventure",
            "Family trip",
            "Romantic getaway",
        ],
    )

    transport = st.selectbox(
        "Preferred transport",
        ["Flexible / suggest best option", "Train", "Bus", "Flight", "Car / road trip"],
    )

    accommodation = st.selectbox(
        "Stay preference",
        ["Budget hotel / hostel", "Mid-range hotel", "Premium hotel", "Homestay / resort"],
    )

    interests = st.multiselect(
        "What do you like?",
        [
            "Nature",
            "Mountains",
            "Beaches",
            "History and culture",
            "Temples",
            "Adventure",
            "Shopping",
            "Food",
            "Photography",
            "Nightlife",
            "Family activities",
        ],
        default=["Nature", "Food"],
    )

    extra = st.text_area(
        "Extra preferences (optional)",
        placeholder="e.g. vegetarian food, less walking, sunrise spots...",
        height=90,
    )

    generate = st.button(
        "✨ Generate my trip",
        type="primary",
        use_container_width=True,
    )

    st.markdown(
        '<div class="sidebar-note">Made for curious travellers 🌍</div>',
        unsafe_allow_html=True,
    )


# -------------------- MAIN HERO --------------------
st.markdown(
    """
    <div class="hero">
        <div class="hero-pill">✦ YOUR PERSONAL AI TRAVEL DESIGNER</div>
        <h1>Go beyond <span>ordinary.</span></h1>
        <p>Dream it. Plan it. Explore it. Build a journey that feels like yours.</p>
        <div class="hero-orbit orbit-one"></div>
        <div class="hero-orbit orbit-two"></div>
        <div class="hero-plane">✈</div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.write("")

# -------------------- QUICK STATS --------------------
stat1, stat2, stat3, stat4 = st.columns(4)

with stat1:
    st.markdown(
        '<div class="metric-card"><div class="metric-icon">🗺️</div>'
        '<div class="metric-label">SMART ITINERARY</div>'
        '<div class="metric-value">Day by day</div></div>',
        unsafe_allow_html=True,
    )
with stat2:
    st.markdown(
        '<div class="metric-card"><div class="metric-icon">💸</div>'
        '<div class="metric-label">BUDGET PLANNER</div>'
        '<div class="metric-value">Cost estimates</div></div>',
        unsafe_allow_html=True,
    )
with stat3:
    st.markdown(
        '<div class="metric-card"><div class="metric-icon">🍜</div>'
        '<div class="metric-label">LOCAL EXPERIENCES</div>'
        '<div class="metric-value">Food & culture</div></div>',
        unsafe_allow_html=True,
    )
with stat4:
    st.markdown(
        '<div class="metric-card"><div class="metric-icon">🎒</div>'
        '<div class="metric-label">TRAVEL READY</div>'
        '<div class="metric-value">Packing tips</div></div>',
        unsafe_allow_html=True,
    )

st.write("")
st.markdown("## 🌌 Your next adventure starts here")
st.markdown(
    "Apni trip details sidebar mein bharo aur AI ko apna personalised travel plan banane do."
)

# -------------------- GENERATE TRIP --------------------
if generate:
    if not origin.strip() or not destination.strip():
        st.error("Please starting city aur destination dono fill karo.")
    elif origin.strip().lower() == destination.strip().lower():
        st.error("Starting city aur destination alag hone chahiye.")
    else:
        prompt = make_prompt(
            destination=destination.strip(),
            origin=origin.strip(),
            days=int(days),
            travellers=int(travellers),
            budget=float(budget),
            travel_style=travel_style,
            interests=interests,
            transport=transport,
            accommodation=accommodation,
            start_date=start_date.isoformat() if start_date else "",
            extra=extra.strip(),
        )

        with st.spinner("✦ SRA  TRAVELLS tumhari perfect journey design kar raha hai..."):
            answer = ask_groq(prompt)

        st.session_state["trip_answer"] = answer
        st.session_state["trip_origin"] = origin.strip()
        st.session_state["trip_destination"] = destination.strip()
        st.session_state["trip_budget"] = float(budget)
        st.session_state["trip_days"] = int(days)
        st.session_state["trip_travellers"] = int(travellers)

# -------------------- RESULTS --------------------
if st.session_state.get("trip_answer"):
    st.divider()
    st.markdown(
        f"""
        <div class="result-banner">
            <div>
                <div class="result-eyebrow">YOUR PERSONALIZED JOURNEY</div>
                <h2>{st.session_state.get("trip_origin", "")} → 
                {st.session_state.get("trip_destination", "")}</h2>
                <p>{st.session_state.get("trip_days", "")} days · 
                {st.session_state.get("trip_travellers", "")} traveller(s) · 
                Budget: {money(st.session_state.get("trip_budget", 0))}</p>
            </div>
            <div class="result-icon">🌍</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab1, tab2, tab3 = st.tabs(
        ["🗺️ AI Itinerary", "💰 Budget Snapshot", "🎒 Travel Checklist"]
    )

    with tab1:
        st.markdown(st.session_state["trip_answer"])
        st.download_button(
            "⬇️ Download trip plan",
            data=st.session_state["trip_answer"],
            file_name="voyara_trip_plan.md",
            mime="text/markdown",
            use_container_width=False,
        )

    with tab2:
        total_budget = st.session_state.get("trip_budget", 0)
        total_days = st.session_state.get("trip_days", 1)
        total_people = st.session_state.get("trip_travellers", 1)

        c1, c2, c3 = st.columns(3)
        c1.metric("Total planned budget", money(total_budget))
        c2.metric("Budget per day", money(total_budget / total_days))
        c3.metric("Budget per traveller", money(total_budget / total_people))

        st.info(
            "Ye tumhare entered budget par based calculations hain. "
            "Actual expenses destination, dates aur availability par depend karenge."
        )

    with tab3:
        st.markdown("### Before you leave")
        checklist = [
            "Valid ID and required travel documents",
            "Tickets and accommodation confirmations",
            "Phone, charger and power bank",
            "Weather-appropriate clothes",
            "Daily medicines and basic first-aid kit",
            "Payment method and emergency cash",
            "Offline maps and important addresses",
            "Check weather and local travel advisories",
        ]

        for item in checklist:
            st.checkbox(item, key=f"pack_{item}")

        st.caption("Checklist tick karte jao as you prepare for your trip.")

else:
    st.markdown(
        """
        <div class="empty-state">
            <div class="empty-emoji">🧳</div>
            <h3>Your next story is waiting.</h3>
            <p>Choose your destination, set your budget, and create a trip
            plan tailored to your travel style.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# -------------------- FOOTER --------------------
st.markdown(
    """
    <div class="footer">
        <span>✈ VOYARA AI</span>
        <span>Explore more. Worry less.</span>
        <span>AI-generated estimates · Verify before booking</span>
    </div>
    """,
    unsafe_allow_html=True,
)
