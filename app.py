
import streamlit as st
import pandas as pd
import plotly.express as px

from modules.air_quality import (
    search_city,
    get_air_quality,
    get_aqi_category
)

from modules.ai_assistant import (
    explain_air_quality,
    ask_air_quality_question
)


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Urban Air Quality Assistant",
    page_icon="🌍",
    layout="wide"
)


# ==========================================
# 2. DASHBOARD DESIGN
# ==========================================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(
        135deg, #e0f7fa 0%, #e8f5e9 50%, #e3f2fd 100%
    );
}

h1 {
    color: #075985 !important;
    font-weight: 800 !important;
}

h2, h3 {
    color: #087e6b !important;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #064e3b, #0f766e);
}

[data-testid="stSidebar"] * {
    color: white !important;
}

[data-testid="stMetric"] {
    background: white;
    border: 1px solid #93c5fd;
    padding: 18px;
    border-radius: 15px;
    box-shadow: 0 4px 12px rgba(0, 80, 120, 0.12);
}

.stButton > button {
    background: linear-gradient(90deg, #059669, #0d9488);
    color: white !important;
    border: none;
    border-radius: 10px;
    font-weight: bold;
    padding: 10px 20px;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. AQI COLOR FUNCTION
# ==========================================

def get_aqi_color(aqi):

    if aqi <= 50:
        return "#16a34a"

    elif aqi <= 100:
        return "#eab308"

    elif aqi <= 150:
        return "#f97316"

    elif aqi <= 200:
        return "#dc2626"

    elif aqi <= 300:
        return "#9333ea"

    else:
        return "#7f1d1d"


# ==========================================
# 4. HEADER
# ==========================================

st.title("🌍 Urban Air Quality Assistant")

st.caption(
    "Understand pollution. Make smarter decisions. Breathe better."
)


# ==========================================
# 5. SIDEBAR CITY SEARCH
# ==========================================

st.sidebar.title("🌿 Air Quality Monitor")

city_name = st.sidebar.text_input(
    "Enter Indian city name",
    value="Tirupati"
)

search_button = st.sidebar.button(
    "🔍 Check Air Quality",
    use_container_width=True
)


# ==========================================
# 6. SESSION STATE
# ==========================================

if "city_data" not in st.session_state:
    st.session_state.city_data = None

if "ai_explanation" not in st.session_state:
    st.session_state.ai_explanation = None

if "map_results" not in st.session_state:
    st.session_state.map_results = None

if "comparison_results" not in st.session_state:
    st.session_state.comparison_results = None


# ==========================================
# 7. CITY SEARCH
# ==========================================

if search_button:

    if city_name.strip():

        with st.spinner("Searching for city..."):

            found_city = search_city(city_name.strip())

            if found_city:

                st.session_state.city_data = found_city
                st.session_state.ai_explanation = None

            else:

                st.sidebar.error(
                    "Indian city not found. Please try another city."
                )

    else:

        st.sidebar.warning("Enter a city name.")


if st.session_state.city_data is None:

    st.info(
        "Enter a city name in the sidebar and click "
        "Check Air Quality."
    )

    st.stop()


# ==========================================
# 8. FETCH CITY DATA
# ==========================================

place = st.session_state.city_data

st.header(
    f"📍 {place['name']}, {place['country']}"
)

if place.get("admin1"):
    st.caption(f"State: {place['admin1']}")

with st.spinner("Fetching air quality data..."):

    data = get_air_quality(
        place["latitude"],
        place["longitude"]
    )


if not data or "error" in data:

    st.error("Unable to retrieve air quality data.")

    if data and data.get("error"):
        st.caption(data["error"])

    st.stop()


# ==========================================
# 9. CURRENT AQI
# ==========================================

current = data.get("current", {})

aqi = current.get("us_aqi")

if aqi is None:

    st.warning("Current AQI is unavailable.")

    st.stop()

aqi = float(aqi)

category = get_aqi_category(aqi)

aqi_color = get_aqi_color(aqi)


# ==========================================
# 10. AQI DISPLAY - ONLY NUMBER
# ==========================================

st.markdown(f"""
<div style="
    background:{aqi_color};
    padding:22px;
    border-radius:16px;
    color:white;
    text-align:center;
    margin:15px 0;
">
    <h1 style="
        color:white !important;
        font-size:70px;
        font-weight:bold;
        margin:0;
    ">
        {round(aqi)}
    </h1>
</div>
""", unsafe_allow_html=True)


# ==========================================
# 11. AQI METRICS
# ==========================================

st.subheader("📊 Current Air Quality")

col1, col2, col3, col4 = st.columns(4)

col1.metric("US AQI", round(aqi))

col2.metric("Category", category)

col3.metric(
    "PM2.5",
    current.get("pm2_5", "N/A")
)

col4.metric(
    "PM10",
    current.get("pm10", "N/A")
)

st.caption(
    "Source: Open-Meteo Air Quality API. "
    "Readings are modeled estimates."
)


# ==========================================
# 12. POLLUTANT INFORMATION
# ==========================================

st.subheader("🧪 Pollutant Information")

pollutants = {
    "PM2.5": current.get("pm2_5"),
    "PM10": current.get("pm10"),
    "Carbon Monoxide": current.get("carbon_monoxide"),
    "Nitrogen Dioxide": current.get("nitrogen_dioxide"),
    "Sulphur Dioxide": current.get("sulphur_dioxide"),
    "Ozone": current.get("ozone")
}

pollution_cols = st.columns(3)

for index, (name, value) in enumerate(pollutants.items()):

    if isinstance(value, (int, float)):
        value = round(value, 2)
    else:
        value = "Unavailable"

    pollution_cols[index % 3].metric(
        name,
        value
    )


st.divider()


# ==========================================
# 13. AIR QUALITY FORECAST
# ==========================================

st.subheader("🔮 Air Quality Forecast")

hourly = data.get("hourly", {})

forecast_df = pd.DataFrame()

if hourly.get("time") and hourly.get("us_aqi"):

    forecast_df = pd.DataFrame({

        "Time": pd.to_datetime(
            hourly["time"],
            errors="coerce"
        ),

        "AQI": pd.to_numeric(
            hourly["us_aqi"],
            errors="coerce"
        )

    }).dropna()

    forecast_df = forecast_df.sort_values("Time")

    current_time = pd.to_datetime(
        current.get("time"),
        errors="coerce"
    )

    if pd.notna(current_time):

        forecast_df = forecast_df[
            forecast_df["Time"] >= current_time
        ]


if not forecast_df.empty:

    period = st.selectbox(
        "Select forecast period",
        ["Next 12 hours", "Next 24 hours", "Next 48 hours"],
        index=1
    )

    hours = int(period.split()[1])

    forecast_view = forecast_df.head(hours)

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Average AQI",
        round(forecast_view["AQI"].mean())
    )

    c2.metric(
        "Highest AQI",
        round(forecast_view["AQI"].max())
    )

    c3.metric(
        "Lowest AQI",
        round(forecast_view["AQI"].min())
    )

    forecast_chart = px.line(
        forecast_view,
        x="Time",
        y="AQI",
        markers=True,
        title="Air Quality Forecast"
    )

    forecast_chart.add_hline(y=50, line_dash="dash")
    forecast_chart.add_hline(y=100, line_dash="dash")

    st.plotly_chart(
        forecast_chart,
        use_container_width=True
    )

else:

    st.info("Forecast information is unavailable.")


st.divider()


# ==========================================
# 14. GEMINI AI ANALYSIS
# ==========================================

st.subheader("🤖 Gemini AI Air Quality Analysis")

if st.button("✨ Generate AI Analysis"):

    with st.spinner("Gemini is analyzing..."):

        explanation = explain_air_quality(
            place["name"],
            round(aqi),
            category,
            pollutants
        )

        st.session_state.ai_explanation = explanation


if st.session_state.ai_explanation:

    st.markdown(
        st.session_state.ai_explanation
    )


st.divider()


# ==========================================
# 15. AI CHATBOT
# ==========================================

st.subheader("💬 Ask Your AI Assistant")

question = st.text_input(
    "Ask about air pollution",
    placeholder="Is it safe to exercise outdoors?"
)

if st.button("Ask Gemini"):

    if question.strip():

        with st.spinner("Preparing answer..."):

            answer = ask_air_quality_question(
                question,
                place["name"],
                round(aqi),
                category
            )

        st.markdown("### AI Response")

        st.write(answer)

    else:

        st.warning("Enter a question.")


# ==========================================
# 16. PERSONALIZED HEALTH RECOMMENDATIONS
# ==========================================

st.divider()

st.header("🩺 Personalized Health Recommendations")

st.write(
    "Get air-quality precautions based on your "
    "health needs and daily activities."
)

health_profile = st.multiselect(
    "Select the profiles that apply to you",
    [
        "Child (under 18)",
        "Older adult (60+)",
        "Respiratory sensitivity",
        "Heart condition",
        "Pregnancy",
        "Outdoor worker",
        "Athlete"
    ],
    key="health_profile"
)

if st.button("🩺 Get My Health Recommendations"):

    if not health_profile:

        st.info(
            "Please select at least one profile."
        )

    else:

        st.subheader("Your Air Quality Status")

        st.metric(
            "Current AQI",
            round(aqi),
            category
        )

        if aqi <= 50:

            st.success(
                "Air quality is good. Normal outdoor "
                "activities are generally suitable."
            )

        elif aqi <= 100:

            st.info(
                "Air quality is moderate. Unusually "
                "sensitive people should consider reducing "
                "prolonged outdoor exertion."
            )

        elif aqi <= 150:

            st.warning(
                "Sensitive groups should reduce prolonged "
                "or heavy outdoor exertion."
            )

        elif aqi <= 200:

            st.error(
                "Air quality is unhealthy. Reduce outdoor "
                "exertion, especially if you are sensitive."
            )

        else:

            st.error(
                "Air quality is very unhealthy or hazardous. "
                "Avoid strenuous outdoor activities and "
                "follow local health guidance."
            )

        recommendations = {

            "Child (under 18)": [
                "Reduce prolonged outdoor exercise when AQI is elevated.",
                "Follow school and local air-quality guidance."
            ],

            "Older adult (60+)": [
                "Avoid strenuous outdoor activity during poor air quality.",
                "Keep prescribed medicines available."
            ],

            "Respiratory sensitivity": [
                "Limit outdoor exertion when air quality is poor.",
                "Follow your existing respiratory care plan."
            ],

            "Heart condition": [
                "Avoid strenuous outdoor activity during unhealthy AQI.",
                "Follow your clinician's advice about physical activity."
            ],

            "Pregnancy": [
                "Reduce prolonged outdoor exposure during poor air quality.",
                "Discuss personal concerns with your healthcare professional."
            ],

            "Outdoor worker": [
                "Take breaks in cleaner indoor spaces where possible.",
                "Follow workplace air-quality and protective-equipment guidance."
            ],

            "Athlete": [
                "Consider moving intense training indoors when AQI is elevated.",
                "Check AQI before outdoor workouts."
            ]
        }

        for profile in health_profile:

            st.markdown(f"### 👤 {profile}")

            for advice in recommendations[profile]:

                st.write("• " + advice)

        st.subheader("🌿 General Precautions")

        st.write(
            """
            - Keep windows closed when outdoor air is polluted.
            - Avoid unnecessary outdoor exertion during poor air quality.
            - Use a suitable air purifier if available.
            - Check local air-quality updates regularly.
            - Seek medical advice for concerning symptoms.
            """
        )

        st.caption(
            "These are general precautions, not medical advice. "
            "Guidance is based on US AQI categories."
        )


# ==========================================
# 17. POLLUTION ALERTS
# ==========================================

st.divider()

st.header("🚨 Pollution Alerts")

st.write(
    "Monitor pollution levels and receive alerts "
    "based on the current city's AQI."
)

st.metric(
    "Current AQI",
    round(aqi),
    category
)

if aqi <= 50:

    st.success(
        "🟢 GOOD AIR QUALITY: Air pollution is low. "
        "Enjoy your usual outdoor activities."
    )

    alert_message = "Good"
    alert_level = "No significant alert"

elif aqi <= 100:

    st.info(
        "🟡 MODERATE AIR QUALITY: Unusually sensitive "
        "people should consider reducing prolonged "
        "outdoor exertion."
    )

    alert_message = "Moderate"
    alert_level = "Sensitive people should take care"

elif aqi <= 150:

    st.warning(
        "🟠 UNHEALTHY FOR SENSITIVE GROUPS: Children, "
        "older adults and people with heart or lung "
        "conditions should reduce prolonged outdoor activity."
    )

    alert_message = "Unhealthy for Sensitive Groups"
    alert_level = "Sensitive groups should take precautions"

elif aqi <= 200:

    st.error(
        "🔴 UNHEALTHY AIR: Everyone may begin to "
        "experience health effects. Reduce outdoor exertion."
    )

    alert_message = "Unhealthy"
    alert_level = "Everyone should reduce outdoor exertion"

elif aqi <= 300:

    st.error(
        "🟣 VERY UNHEALTHY AIR: Health alert. "
        "Avoid strenuous outdoor activities and "
        "follow local health guidance."
    )

    alert_message = "Very Unhealthy"
    alert_level = "Health alert"

else:

    st.error(
        "🟤 HAZARDOUS AIR QUALITY: Serious health warning. "
        "Avoid outdoor activities and follow official "
        "local emergency guidance."
    )

    alert_message = "Hazardous"
    alert_level = "Serious health warning"


st.subheader("📋 Alert Details")

alert_col1, alert_col2 = st.columns(2)

alert_col1.metric(
    "Alert Level",
    alert_message
)

alert_col2.metric(
    "Recommended Action",
    alert_level
)


st.subheader("🛡️ Recommended Safety Actions")

if aqi > 100:

    st.write(
        """
        - Reduce prolonged outdoor activities.
        - Avoid strenuous outdoor exercise.
        - Keep windows closed when outdoor pollution is high.
        - Use a suitable air purifier if available.
        - Follow local air-quality advisories.
        """
    )

else:

    st.write(
        """
        - Continue checking air quality regularly.
        - Maintain good indoor ventilation when outdoor air is clean.
        - Follow local air-quality updates.
        """
    )


st.caption(
    f"Alert for {place['name']} based on the latest "
    "available modeled US AQI reading from Open-Meteo."
)

st.caption(
    "These are in-app alerts. They do not send SMS, "
    "email or push notifications when the app is closed."
)


st.divider()


# ==========================================
# 18. INDIAN AIR QUALITY MAP
# ==========================================

st.header("🗺️ Indian Air Quality Map")

st.write(
    "Explore modeled air quality across different Indian cities."
)

indian_cities = [
    "Tirupati",
    "Chittoor",
    "Kochi",
    "Thiruvananthapuram",
    "Kozhikode",
    "Bengaluru",
    "Hyderabad",
    "Chennai",
    "Delhi",
    "Mumbai",
    "Kolkata",
    "Pune",
    "Vijayawada",
    "Visakhapatnam"
]

selected_map_cities = st.multiselect(
    "Select cities for the map",
    indian_cities,
    default=[
        "Tirupati",
        "Chittoor",
        "Bengaluru",
        "Hyderabad",
        "Chennai"
    ],
    key="map_city_selection"
)

if st.button(
    "🌍 Load Indian Air Quality Map",
    use_container_width=True
):

    if not selected_map_cities:

        st.warning("Select at least one city.")

    else:

        map_rows = []

        progress = st.progress(0)

        for index, city in enumerate(selected_map_cities):

            location = search_city(city)

            if location:

                city_data = get_air_quality(
                    location["latitude"],
                    location["longitude"]
                )

                if city_data and "error" not in city_data:

                    city_current = city_data.get("current", {})

                    city_aqi = city_current.get("us_aqi")

                    if city_aqi is not None:

                        map_rows.append({

                            "City": location["name"],

                            "State": location.get("admin1", ""),

                            "latitude": location["latitude"],

                            "longitude": location["longitude"],

                            "AQI": round(float(city_aqi)),

                            "Category": get_aqi_category(city_aqi)

                        })

            progress.progress(
                (index + 1) / len(selected_map_cities)
            )

        progress.empty()

        st.session_state.map_results = map_rows


if st.session_state.map_results is not None:

    map_df = pd.DataFrame(
        st.session_state.map_results
    )

    if not map_df.empty:

        st.success(
            f"Loaded AQI readings for {len(map_df)} cities."
        )

        st.subheader("📍 Geographic AQI Map")

        st.map(
            map_df,
            latitude="latitude",
            longitude="longitude",
            size=100
        )

        st.subheader("📋 City AQI Details")

        st.dataframe(
            map_df[
                ["City", "State", "AQI", "Category"]
            ],
            use_container_width=True,
            hide_index=True
        )

        st.subheader("📊 City Pollution Comparison")

        map_chart = px.bar(
            map_df,
            x="City",
            y="AQI",
            color="Category",
            text="AQI",
            title="AQI Across Indian Cities"
        )

        st.plotly_chart(
            map_chart,
            use_container_width=True
        )

        cleanest = map_df.loc[
            map_df["AQI"].idxmin()
        ]

        most_polluted = map_df.loc[
            map_df["AQI"].idxmax()
        ]

        col1, col2 = st.columns(2)

        col1.metric(
            "🌿 Lowest AQI",
            cleanest["City"],
            f"AQI {cleanest['AQI']}"
        )

        col2.metric(
            "⚠️ Highest AQI",
            most_polluted["City"],
            f"AQI {most_polluted['AQI']}"
        )

    else:

        st.error(
            "No AQI readings were available for the selected cities."
        )


st.divider()


# ==========================================
# 19. MULTIPLE CITY COMPARISON
# ==========================================

st.header("🏙️ Multiple City Comparison")

comparison_cities = st.multiselect(
    "Choose cities to compare",
    indian_cities,
    default=[
        "Tirupati",
        "Bengaluru",
        "Hyderabad",
        "Chennai"
    ],
    key="comparison_city_selection"
)

if st.button("📊 Compare Cities"):

    comparison_rows = []

    if not comparison_cities:

        st.warning("Select at least one city to compare.")

    else:

        progress = st.progress(0)

        for index, city in enumerate(comparison_cities):

            location = search_city(city)

            if location:

                city_data = get_air_quality(
                    location["latitude"],
                    location["longitude"]
                )

                if city_data and "error" not in city_data:

                    city_current = city_data.get("current", {})

                    city_aqi = city_current.get("us_aqi")

                    if city_aqi is not None:

                        comparison_rows.append({

                            "City": location["name"],

                            "AQI": round(float(city_aqi)),

                            "Category": get_aqi_category(city_aqi)

                        })

            progress.progress(
                (index + 1) / len(comparison_cities)
            )

        progress.empty()

        st.session_state.comparison_results = comparison_rows


if st.session_state.comparison_results is not None:

    comparison_df = pd.DataFrame(
        st.session_state.comparison_results
    )

    if not comparison_df.empty:

        comparison_df = comparison_df.sort_values(
            "AQI"
        )

        st.dataframe(
            comparison_df,
            use_container_width=True,
            hide_index=True
        )

        comparison_chart = px.bar(
            comparison_df,
            x="City",
            y="AQI",
            color="Category",
            text="AQI",
            title="City AQI Comparison"
        )

        st.plotly_chart(
            comparison_chart,
            use_container_width=True
        )

    else:

        st.warning("No city comparison data available.")


# ==========================================
# 20. FOOTER
# ==========================================

st.divider()

st.caption(
    "🌍 Urban Air Quality Assistant | PromptWars Challenge 6"
)

st.caption(
    "Data source: Open-Meteo. Readings are modeled estimates."
)

st.caption(
    "Health recommendations and pollution alerts are "
    "general information, not medical advice."
)
