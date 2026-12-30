
import streamlit as st
import pandas as pd
import numpy as np
import requests
import joblib
import plotly.graph_objects as go

st.set_page_config(
    page_title="Worldwide Weather Forecast",
    page_icon="🌍",
    layout="wide"
)

# Load trained model
@st.cache_resource
def load_model():
    return joblib.load("worldwide_weather_models_small.pkl")

try:
    bundle = load_model()
    models = bundle["models"]
    rain_model = bundle["rain_model"]
    FEATURES = bundle["features"]
except Exception as e:
    st.error(f"Model loading error: {e}")
    st.stop()

# Professional dashboard styling
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #07152e, #102b4e);
    color: white;
}
h1, h2, h3, p, label {
    color: white !important;
}
div[data-testid="stMetric"] {
    background: #17395e;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #31577d;
}
div[data-testid="stMetricValue"] {
    color: #55d6ff;
}
.stButton button {
    background: #00a8cc;
    color: white;
    border-radius: 9px;
    border: none;
}
div[data-testid="stTextInput"] input {
    background-color: #ffffff !important;
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    border: 1px solid #9ca3af !important;
}
div[data-testid="stTextInput"] input::placeholder {
    color: #555555 !important;
    opacity: 1 !important;
}
</style>
""", unsafe_allow_html=True)

# Dashboard heading
st.title("🌍 Worldwide Weather Forecasting System")
st.caption("AI-powered next-day weather prediction for locations worldwide")

# Location input
st.sidebar.title("📍 Location Settings")
city = st.sidebar.text_input("Enter City Name", "Multan")

if st.sidebar.button("Predict Weather", use_container_width=True):

    if not city.strip():
        st.error("Please enter a city name.")
        st.stop()

    with st.spinner("Finding location and analyzing weather..."):

        try:
            # Geocoding
            geo_url = "https://geocoding-api.open-meteo.com/v1/search"

            geo_response = requests.get(
                geo_url,
                params={
                    "name": city,
                    "count": 1,
                    "language": "en"
                },
                timeout=20
            )

            geo_response.raise_for_status()
            geo_data = geo_response.json()

            if not geo_data.get("results"):
                st.error("Location not found. Please try another city.")
                st.stop()

            place = geo_data["results"][0]

            latitude = place["latitude"]
            longitude = place["longitude"]
            city_name = place["name"]
            country = place.get("country", "")

            # Weather API
            weather_url = "https://api.open-meteo.com/v1/forecast"

            params = {
                "latitude": latitude,
                "longitude": longitude,
                "daily": [
                    "temperature_2m_mean",
                    "temperature_2m_min",
                    "temperature_2m_max",
                    "relative_humidity_2m_mean",
                    "precipitation_sum",
                    "rain_sum",
                    "wind_speed_10m_max",
                    "pressure_msl_mean",
                    "cloud_cover_mean"
                ],
                "past_days": 7,
                "forecast_days": 2,
                "timezone": "auto"
            }

            response = requests.get(
                weather_url,
                params=params,
                timeout=30
            )

            response.raise_for_status()

            daily = pd.DataFrame(response.json()["daily"])

            # Latest available daily record
            daily["time"] = pd.to_datetime(daily["time"])

            valid = daily.dropna(
                subset=["temperature_2m_mean"]
            )

            if len(valid) == 0:
                st.error("Weather data is not available.")
                st.stop()

            today = valid.iloc[-3] if len(valid) >= 3 else valid.iloc[-1]

            date = today["time"]

            # Prepare model input
            row = {
                "latitude": latitude,
                "longitude": longitude,
                "temperature": today["temperature_2m_mean"],
                "min_temp": today["temperature_2m_min"],
                "max_temp": today["temperature_2m_max"],
                "humidity": today["relative_humidity_2m_mean"],
                "precipitation": today["precipitation_sum"],
                "rainfall": today["rain_sum"],
                "wind_speed": today["wind_speed_10m_max"],
                "pressure": today["pressure_msl_mean"],
                "cloud_cover": today["cloud_cover_mean"],
                "day_sin": np.sin(2*np.pi*date.dayofyear/365.25),
                "day_cos": np.cos(2*np.pi*date.dayofyear/365.25),
                "month_sin": np.sin(2*np.pi*date.month/12),
                "month_cos": np.cos(2*np.pi*date.month/12)
            }

            X = pd.DataFrame([row])[FEATURES]

            # Predictions
            predictions = {
                name: float(model.predict(X)[0])
                for name, model in models.items()
            }

            rain_probability = float(
                rain_model.predict_proba(X)[0][1] * 100
            )

            # Display location
            st.success(f"Location: {city_name}, {country}")

            st.subheader("🌤️ Tomorrow's Predicted Weather")

            c1, c2, c3, c4 = st.columns(4)

            c1.metric(
                "Temperature",
                f"{predictions['Temperature']:.1f} °C"
            )

            c2.metric(
                "Rainfall",
                f"{max(0, predictions['Rainfall']):.1f} mm"
            )

            c3.metric(
                "Wind Speed",
                f"{max(0, predictions['Wind Speed']):.1f} km/h"
            )

            c4.metric(
                "Humidity",
                f"{np.clip(predictions['Humidity'], 0, 100):.1f}%"
            )

            # Rain probability
            st.subheader("🌧️ Rain Prediction")

            st.progress(
                int(np.clip(rain_probability, 0, 100))
            )

            st.write(
                f"Rain probability: {rain_probability:.1f}%"
            )

            # Weather graph
            st.subheader("📊 Weather Prediction Graph")

            chart = go.Figure()

            chart.add_trace(go.Bar(
                x=[
                    "Temperature",
                    "Rainfall",
                    "Wind Speed",
                    "Humidity"
                ],
                y=[
                    predictions["Temperature"],
                    max(0, predictions["Rainfall"]),
                    max(0, predictions["Wind Speed"]),
                    np.clip(predictions["Humidity"], 0, 100)
                ],
                text=[
                    f"{predictions['Temperature']:.1f} °C",
                    f"{max(0, predictions['Rainfall']):.1f} mm",
                    f"{max(0, predictions['Wind Speed']):.1f} km/h",
                    f"{np.clip(predictions['Humidity'], 0, 100):.1f}%"
                ],
                textposition="auto",
                marker=dict(color="#168bd2")
            ))

            chart.update_layout(
                template="plotly_dark",
                paper_bgcolor="#102b4e",
                plot_bgcolor="#102b4e",
                font=dict(color="white", size=14),
                title=dict(
                    text="Predicted Weather Parameters",
                    font=dict(color="white", size=22)
                ),
                xaxis=dict(
                    title="Weather Parameters",
                    color="white",
                    tickfont=dict(color="white", size=13),
                    gridcolor="#45617d",
                    linecolor="white"
                ),
                yaxis=dict(
                    title="Predicted Values",
                    color="white",
                    tickfont=dict(color="white", size=13),
                    gridcolor="#45617d",
                    linecolor="white"
                ),
                height=420
            )

            st.plotly_chart(
                chart,
                use_container_width=True
            )

            # Prediction summary
            st.subheader("📋 Prediction Summary")

            summary = pd.DataFrame({
                "Weather Parameter": [
                    "Temperature",
                    "Rainfall",
                    "Wind Speed",
                    "Humidity",
                    "Rain Probability"
                ],
                "Predicted Value": [
                    f"{predictions['Temperature']:.2f} °C",
                    f"{max(0, predictions['Rainfall']):.2f} mm",
                    f"{max(0, predictions['Wind Speed']):.2f} km/h",
                    f"{np.clip(predictions['Humidity'], 0, 100):.2f}%",
                    f"{rain_probability:.2f}%"
                ]
            })

            st.dataframe(
                summary,
                use_container_width=True
            )

            st.caption(
                "Note: These are machine-learning model estimates, "
                "not official meteorological forecasts."
            )

        except Exception as e:
            st.error(f"Something went wrong: {e}")

else:
    st.info(
        "Enter a city name in the sidebar and click Predict Weather."
    )

    st.markdown("""
    ### Dashboard Features

    - Worldwide city search
    - AI-based next-day weather predictions
    - Temperature, rainfall, wind and humidity
    - Rain probability
    - Weather prediction graphs
    """)


