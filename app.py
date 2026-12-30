
# ============================================================
# WORLDWIDE WEATHER FORECASTING SYSTEM
# COMPLETE COLAB DASHBOARD + CLICKABLE 3D EARTH
# ============================================================

%pip -q install plotly requests ipywidgets

import requests
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.io as pio
import ipywidgets as widgets

from IPython.display import display, HTML, clear_output
from html import escape
from google.colab import output

output.enable_custom_widget_manager()

# ============================================================
# 1. CHECK TRAINED MODELS
# ============================================================

if "models" not in globals():
    raise ValueError("Run your model training cell first.")

if "rain_model" not in globals():
    raise ValueError("Rain model is not loaded.")

if "FEATURES" not in globals():
    raise ValueError("FEATURES is not loaded.")

required_models = ["Temperature", "Rainfall", "Wind Speed", "Humidity"]

for name in required_models:
    if name not in models:
        raise ValueError(
            f"{name} model missing. Available models: {list(models.keys())}"
        )

# ============================================================
# 2. LOCATION FUNCTIONS
# ============================================================

def get_coordinates(city_name):

    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": city_name,
        "count": 5,
        "language": "en",
        "format": "json"
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    results = response.json().get("results", [])

    if not results:
        raise ValueError("Location not found. Try another city.")

    place = results[0]

    return {
        "name": place["name"],
        "country": place.get("country", "Unknown"),
        "latitude": float(place["latitude"]),
        "longitude": float(place["longitude"]),
        "timezone": place.get("timezone", "auto")
    }


def get_place_by_coordinates(latitude, longitude):

    url = "https://nominatim.openstreetmap.org/reverse"

    headers = {
        "User-Agent": "WorldwideWeatherForecastingStudentProject/1.0"
    }

    params = {
        "lat": latitude,
        "lon": longitude,
        "format": "json",
        "zoom": 10
    }

    response = requests.get(
        url,
        params=params,
        headers=headers,
        timeout=30
    )

    response.raise_for_status()

    address = response.json().get("address", {})

    name = (
        address.get("city")
        or address.get("town")
        or address.get("village")
        or address.get("municipality")
        or address.get("county")
        or address.get("state")
        or "Selected Location"
    )

    return {
        "name": name,
        "country": address.get("country", "Unknown"),
        "latitude": float(latitude),
        "longitude": float(longitude),
        "timezone": "auto"
    }


# ============================================================
# 3. WEATHER DATA FUNCTION
# ============================================================

def get_weather_data(place):

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": place["latitude"],
        "longitude": place["longitude"],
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

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    data = response.json()
    daily = pd.DataFrame(data["daily"])

    if len(daily) < 3:
        raise ValueError("Not enough weather data returned by the API.")

    input_row = daily.iloc[-3]
    input_date = pd.to_datetime(input_row["time"])

    features = {
        "latitude": data["latitude"],
        "longitude": data["longitude"],
        "temperature": input_row["temperature_2m_mean"],
        "min_temp": input_row["temperature_2m_min"],
        "max_temp": input_row["temperature_2m_max"],
        "humidity": input_row["relative_humidity_2m_mean"],
        "precipitation": input_row["precipitation_sum"],
        "rainfall": input_row["rain_sum"],
        "wind_speed": input_row["wind_speed_10m_max"],
        "pressure": input_row["pressure_msl_mean"],
        "cloud_cover": input_row["cloud_cover_mean"],
        "day_sin": np.sin(
            2 * np.pi * input_date.dayofyear / 365.25
        ),
        "day_cos": np.cos(
            2 * np.pi * input_date.dayofyear / 365.25
        ),
        "month_sin": np.sin(
            2 * np.pi * input_date.month / 12
        ),
        "month_cos": np.cos(
            2 * np.pi * input_date.month / 12
        )
    }

    X = pd.DataFrame([features])[FEATURES]

    return X, daily, input_date


# ============================================================
# 4. PROFESSIONAL DASHBOARD STYLE
# ============================================================

display(HTML("""
<style>
.weather-dashboard {
    font-family: Arial, sans-serif;
    color: #eaf2ff;
    background: #101c32;
    padding: 24px;
    border-radius: 18px;
    margin: 12px 0;
}
.weather-dashboard .eyebrow {
    color: #8da9d5;
    font-size: 12px;
    letter-spacing: 2px;
    font-weight: bold;
}
.weather-dashboard h1 {
    color: white;
    font-size: 28px;
    margin: 8px 0;
}
.weather-dashboard .sub {
    color: #aabbd5;
    font-size: 14px;
}
.weather-dashboard .location {
    background: #1a2b49;
    border: 1px solid #314969;
    padding: 17px;
    border-radius: 13px;
    margin-top: 18px;
}
.weather-dashboard .location-name {
    color: white;
    font-size: 21px;
    font-weight: bold;
}
.weather-dashboard .muted {
    color: #aabbd5;
    font-size: 12px;
}
.weather-dashboard .weather-card {
    background: #1a2b49;
    border: 1px solid #314969;
    border-radius: 13px;
    padding: 17px;
    min-height: 105px;
}
.weather-dashboard .card-label {
    color: #aabbd5;
    font-size: 13px;
}
.weather-dashboard .card-value {
    color: white;
    font-size: 27px;
    font-weight: bold;
    margin-top: 12px;
}
.weather-dashboard .card-icon {
    font-size: 22px;
}
.weather-dashboard .section-title {
    color: white;
    font-size: 17px;
    font-weight: bold;
    margin: 20px 0 10px;
}
.weather-dashboard .status {
    background: #1a2b49;
    border: 1px solid #314969;
    border-radius: 13px;
    padding: 17px;
}
.weather-dashboard .footer {
    color: #8297b7;
    font-size: 11px;
    margin-top: 20px;
    border-top: 1px solid #314969;
    padding-top: 12px;
}
</style>
"""))


# ============================================================
# 5. CREATE 3D EARTH
# ============================================================

# Simplified continent outlines
continents = [
    [(-168,72),(-140,70),(-125,55),(-130,48),(-120,32),
     (-97,15),(-82,9),(-78,25),(-60,48),(-80,60),(-105,72)],

    [(-82,12),(-70,8),(-50,-5),(-45,-20),(-55,-35),
     (-68,-55),(-75,-40)],

    [(-12,72),(25,72),(55,58),(45,40),(35,30),
     (40,-10),(25,-35),(10,-35),(-5,-20),(-18,5)],

    [(-10,36),(5,45),(25,48),(40,55),(60,65),
     (90,70),(120,60),(145,50),(160,60),(180,55),
     (160,35),(140,30),(125,15),(105,5),(85,8),
     (70,25),(55,20),(45,5),(35,25),(20,35)],

    [(112,-11),(130,-10),(153,-25),(145,-40),
     (120,-35),(113,-25)],

    [(45,-13),(50,-17),(49,-25),(44,-22)]
]


def inside_polygon(lon, lat, polygon):

    inside = False
    j = len(polygon) - 1

    for i in range(len(polygon)):

        x1, y1 = polygon[i]
        x2, y2 = polygon[j]

        if (y1 > lat) != (y2 > lat):

            cross = (
                (x2-x1)*(lat-y1)/(y2-y1+1e-12) + x1
            )

            if lon < cross:
                inside = not inside

        j = i

    return inside


# Earth surface resolution
latitudes = np.linspace(-90, 90, 181)
longitudes = np.linspace(-180, 180, 361)

LAT, LON = np.meshgrid(latitudes, longitudes)

land = np.zeros(LAT.shape)

for i in range(LAT.shape[0]):

    for j in range(LAT.shape[1]):

        for polygon in continents:

            if inside_polygon(LON[i, j], LAT[i, j], polygon):
                land[i, j] = 1
                break


lat_rad = np.radians(LAT)
lon_rad = np.radians(LON)

X = np.cos(lat_rad) * np.cos(lon_rad)
Y = np.cos(lat_rad) * np.sin(lon_rad)
Z = np.sin(lat_rad)


# Clickable points every 1 degree
point_lats = np.arange(-89, 90, 1)
point_lons = np.arange(-179, 180, 1)

PLAT, PLON = np.meshgrid(point_lats, point_lons)

plat = PLAT.flatten()
plon = PLON.flatten()

pr = np.radians(plat)
lr = np.radians(plon)

px = 1.006 * np.cos(pr) * np.cos(lr)
py = 1.006 * np.cos(pr) * np.sin(lr)
pz = 1.006 * np.sin(pr)


earth_fig = go.Figure()

# Earth surface
earth_fig.add_trace(go.Surface(
    x=X,
    y=Y,
    z=Z,
    surfacecolor=land,
    colorscale=[
        [0, "#07518A"],
        [0.49, "#147CB5"],
        [0.50, "#287B43"],
        [1, "#83B85C"]
    ],
    cmin=0,
    cmax=1,
    showscale=False,
    lighting=dict(
        ambient=0.65,
        diffuse=0.85,
        specular=0.35,
        roughness=0.8
    ),
    hoverinfo="skip",
    name="Earth"
))

# Location points
earth_fig.add_trace(go.Scatter3d(
    x=px,
    y=py,
    z=pz,
    mode="markers",
    marker=dict(
        size=2.5,
        color="white",
        opacity=0.45
    ),
    customdata=np.column_stack((plat, plon)),
    hovertemplate=(
        "Latitude: %{customdata[0]}°<br>"
        "Longitude: %{customdata[1]}°"
        "<extra>Click to select</extra>"
    ),
    name="Locations"
))

# Selected location pin
earth_fig.add_trace(go.Scatter3d(
    x=[],
    y=[],
    z=[],
    mode="markers",
    marker=dict(
        size=10,
        color="#FF3030",
        symbol="diamond",
        line=dict(color="white", width=2)
    ),
    name="Selected Location"
))

earth_fig.update_layout(
    title="🌍 INTERACTIVE 3D EARTH — CLICK ANY LOCATION",
    width=950,
    height=680,
    paper_bgcolor="#071426",
    font=dict(color="white"),
    margin=dict(l=0, r=0, t=60, b=0),
    scene=dict(
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        zaxis=dict(visible=False),
        bgcolor="#071426",
        aspectmode="cube",
        camera=dict(eye=dict(x=1.6, y=1.6, z=1.1)),
        dragmode="orbit"
    ),
    showlegend=False
)


# ============================================================
# 6. DASHBOARD WIDGETS
# ============================================================

city_input = widgets.Text(
    value="London",
    placeholder="Enter city: Lahore, Tokyo, Paris...",
    layout=widgets.Layout(width="70%", height="42px")
)

search_button = widgets.Button(
    description="Search Weather",
    button_style="success",
    icon="search",
    layout=widgets.Layout(width="180px", height="42px")
)

dashboard_output = widgets.Output(
    layout=widgets.Layout(width="100%")
)

status_output = widgets.Output(
    layout=widgets.Layout(width="100%")
)


# ============================================================
# 7. WEATHER PREDICTION AND COMPLETE REPORT
# ============================================================

def show_weather(place):

    X_input, daily, input_date = get_weather_data(place)

    # Exact trained model names from your notebook
    temperature = float(models["Temperature"].predict(X_input)[0])
    rainfall = float(models["Rainfall"].predict(X_input)[0])
    wind = float(models["Wind Speed"].predict(X_input)[0])
    humidity = float(models["Humidity"].predict(X_input)[0])

    probabilities = rain_model.predict_proba(X_input)[0]
    classes = list(rain_model.classes_)

    rain_probability = float(
        probabilities[classes.index(1)] * 100
    )

    rain_probability = np.clip(rain_probability, 0, 100)

    rainfall = max(0, rainfall)
    wind = max(0, wind)
    humidity = np.clip(humidity, 0, 100)

    forecast_date = input_date + pd.Timedelta(days=1)

    rain_status = (
        "Rain likely"
        if rain_probability >= 50
        else "Rain less likely"
    )

    status_color = (
        "#f3b64b"
        if rain_probability >= 50
        else "#38c98b"
    )

    # Selected location at the top
    location_html = f"""
    <div class="weather-dashboard">
        <div class="location">
            <div class="eyebrow">CURRENTLY SELECTED LOCATION</div>

            <div class="location-name">
                📍 {escape(place['name'])}, {escape(place['country'])}
            </div>

            <div class="muted">
                Latitude: {place['latitude']:.5f}
                &nbsp; | &nbsp;
                Longitude: {place['longitude']:.5f}
            </div>

            <div class="muted" style="margin-top:8px">
                NEXT DAY FORECAST:
                {forecast_date.strftime('%d %B %Y')}
            </div>
        </div>
    </div>
    """

    display(HTML(location_html))

    # Weather cards
    cards = [
        ("🌡️", "Temperature", f"{temperature:.1f} °C"),
        ("🌧️", "Rainfall", f"{rainfall:.1f} mm"),
        ("💨", "Wind Speed", f"{wind:.1f} km/h"),
        ("💧", "Humidity", f"{humidity:.1f} %")
    ]

    card_html = """
    <div class="weather-dashboard">
        <div class="section-title">Tomorrow's Weather Overview</div>

        <div style="
            display:grid;
            grid-template-columns:repeat(2,minmax(0,1fr));
            gap:12px;
        ">
    """

    for icon, label, value in cards:

        card_html += f"""
        <div class="weather-card">
            <div class="card-icon">{icon}</div>
            <div class="card-label">{label}</div>
            <div class="card-value">{value}</div>
        </div>
        """

    card_html += "</div>"

    # Rain probability
    card_html += f"""
        <div class="section-title">Rain Probability</div>

        <div class="status">
            <div style="
                display:flex;
                justify-content:space-between;
                align-items:center;
            ">
                <span style="color:#aabbd5">{rain_status}</span>

                <strong style="font-size:22px;color:white">
                    {rain_probability:.1f}%
                </strong>
            </div>

            <div style="
                background:#314969;
                border-radius:20px;
                height:12px;
                margin-top:13px;
                overflow:hidden;
            ">
                <div style="
                    width:{rain_probability:.1f}%;
                    background:{status_color};
                    height:12px;
                    border-radius:20px;
                "></div>
            </div>
        </div>

        <div class="footer">
            Predictions generated using your trained Random Forest models.
            Weather input data: Open-Meteo API.
        </div>
    </div>
    """

    display(HTML(card_html))

    # Temperature graph
    chart_data = daily.copy()
    chart_data["time"] = pd.to_datetime(chart_data["time"])

    recent = chart_data.iloc[-8:-1].copy()

    temperature_chart = go.Figure()

    temperature_chart.add_trace(go.Scatter(
        x=recent["time"],
        y=recent["temperature_2m_mean"],
        mode="lines+markers",
        name="Historical Temperature",
        line=dict(width=3, color="#3b82f6")
    ))

    temperature_chart.add_trace(go.Scatter(
        x=[forecast_date],
        y=[temperature],
        mode="markers",
        name="ML Predicted Temperature",
        marker=dict(
            size=15,
            color="#f59e0b",
            symbol="star"
        )
    ))

    temperature_chart.update_layout(
        title="Temperature Trend & Next-Day Prediction",
        xaxis_title="Date",
        yaxis_title="Temperature (°C)",
        template="plotly_dark",
        paper_bgcolor="#101c32",
        plot_bgcolor="#1a2b49",
        font=dict(color="white"),
        height=400,
        legend=dict(orientation="h", y=-0.2),
        margin=dict(l=35, r=25, t=65, b=70)
    )

    temperature_chart.update_xaxes(showgrid=False)
    temperature_chart.update_yaxes(gridcolor="#314969")

    display(temperature_chart)

    # Detailed report
    forecast_table = pd.DataFrame({
        "Weather Parameter": [
            "Temperature",
            "Rainfall",
            "Wind Speed",
            "Humidity",
            "Rain Probability"
        ],
        "Predicted Value": [
            f"{temperature:.2f} °C",
            f"{rainfall:.2f} mm",
            f"{wind:.2f} km/h",
            f"{humidity:.2f} %",
            f"{rain_probability:.2f} %"
        ]
    })

    display(HTML("""
    <div style="
        font-size:17px;
        font-weight:bold;
        margin:15px 0 8px;
        color:#31527a;
    ">
        Detailed Prediction Report
    </div>
    """))

    display(forecast_table)


# ============================================================
# 8. HANDLE CITY SEARCH
# ============================================================

def run_city_search(button=None):

    with dashboard_output:

        clear_output(wait=True)

        try:

            city = city_input.value.strip()

            if not city:
                print("Please enter a city name.")
                return

            place = get_coordinates(city)

            show_weather(place)

        except Exception as error:

            display(HTML(f"""
            <div style="
                background:#fff0f0;
                color:#a12626;
                padding:15px;
                border-radius:10px;
            ">
                <b>Unable to generate forecast</b><br>
                {escape(str(error))}
            </div>
            """))


search_button.on_click(run_city_search)


# ============================================================
# 9. HANDLE CLICKED EARTH LOCATION
# ============================================================

def select_globe_location(latitude, longitude):

    latitude = float(latitude)
    longitude = float(longitude)

    with status_output:

        clear_output(wait=True)
        print("Detecting selected location...")

    with dashboard_output:

        clear_output(wait=True)

        try:

            place = get_place_by_coordinates(
                latitude,
                longitude
            )

            # Update search field with selected place name
            city_input.value = place["name"]

            show_weather(place)

            with status_output:
                clear_output(wait=True)
                print(
                    "Selected:",
                    place["name"],
                    "|",
                    place["country"]
                )

        except Exception as error:

            with status_output:
                clear_output(wait=True)
                print("Location prediction error:", str(error))


output.register_callback(
    "weather.select_location",
    select_globe_location
)


# ============================================================
# 10. DISPLAY GLOBE AND CONNECT CLICK EVENT
# ============================================================

display(HTML("""
<div class="weather-dashboard">
    <div class="eyebrow">SMART CLIMATE TECHNOLOGY</div>
    <h1>🌍 Worldwide Weather Forecasting System</h1>
    <div class="sub">
        Rotate the 3D Earth and click any location to predict its weather.
    </div>
</div>
"""))

display(HTML("""
<div style="
    background:#071426;
    color:#b8cbe0;
    padding:12px 18px;
    border-radius:10px;
    margin:10px 0;
">
    Drag to rotate • Scroll to zoom • Click the globe to select a location
</div>
"""))

# Unique Plotly chart ID
globe_html = pio.to_html(
    earth_fig,
    full_html=False,
    include_plotlyjs="cdn",
    div_id="earth_globe",
    config={
        "scrollZoom": True,
        "responsive": True
    }
)

display(HTML(globe_html))

# Connect the click handler after the chart is rendered
connection_result = output.eval_js("""
new Promise((resolve, reject) => {

    let attempts = 0;

    function connectEarth() {

        const chart = document.getElementById("earth_globe");

        if (!chart || !chart.data || !window.Plotly) {

            attempts++;

            if (attempts > 60) {
                reject("Could not connect the Earth click event.");
                return;
            }

            setTimeout(connectEarth, 500);
            return;
        }

        if (chart.dataset.weatherConnected === "yes") {
            resolve("Earth click event already connected.");
            return;
        }

        chart.dataset.weatherConnected = "yes";

        chart.on("plotly_click", function(eventData) {

            if (!eventData.points || !eventData.points.length) {
                return;
            }

            const point = eventData.points[0];

            let latitude;
            let longitude;

            // Click on the clickable location points
            if (point.curveNumber === 1 && point.customdata) {

                latitude = Number(point.customdata[0]);
                longitude = Number(point.customdata[1]);

            }

            // Click directly on the Earth surface
            else if (
                point.curveNumber === 0 &&
                point.x !== undefined &&
                point.y !== undefined &&
                point.z !== undefined
            ) {

                const x = Number(point.x);
                const y = Number(point.y);
                const z = Number(point.z);

                latitude = Math.asin(
                    Math.max(-1, Math.min(1, z))
                ) * 180 / Math.PI;

                longitude = Math.atan2(y, x) * 180 / Math.PI;

            }

            else {
                return;
            }

            // Keep coordinates within valid ranges
            latitude = Math.max(-90, Math.min(90, latitude));
            longitude = ((longitude + 180) % 360 + 360) % 360 - 180;

            // Move the red pin
            const latRad = latitude * Math.PI / 180;
            const lonRad = longitude * Math.PI / 180;

            const pinX = 1.02 * Math.cos(latRad) * Math.cos(lonRad);
            const pinY = 1.02 * Math.cos(latRad) * Math.sin(lonRad);
            const pinZ = 1.02 * Math.sin(latRad);

            Plotly.restyle(chart, {
                x: [[pinX]],
                y: [[pinY]],
                z: [[pinZ]]
            }, [2]);

            // Send coordinates to Python
            google.colab.kernel.invokeFunction(
                "weather.select_location",
                [latitude, longitude],
                {}
            );

        });

        resolve("Earth click event connected successfully.");
    }

    connectEarth();
})
""")

print("Earth connection:", connection_result)


# ============================================================
# 11. CITY SEARCH + WEATHER RESULTS
# ============================================================

display(HTML("""
<div class="weather-dashboard">
    <div class="eyebrow">LOCATION SEARCH</div>
    <h1>Search Weather by City</h1>
    <div class="sub">
        You can select a location on the Earth or search a city here.
    </div>
</div>
"""))

display(
    widgets.HBox(
        [city_input, search_button],
        layout=widgets.Layout(
            width="100%",
            align_items="center",
            gap="10px"
        )
    )
)

display(status_output)
display(dashboard_output)

# Load initial London weather
run_city_search()
