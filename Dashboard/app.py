import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Where Should You Live in Spain?",
    page_icon="🇪🇸",
    layout="wide"
)

# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Data" / "Clean"

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data():

    scores = pd.read_csv(DATA_DIR / "city_scores_final.csv")
    master = pd.read_csv(DATA_DIR / "master_city_data.csv")
    coordinates = pd.read_csv(DATA_DIR / "city_coordinates.csv")

    cities = scores.merge(
        coordinates,
        on="City",
        how="left"
    )

    return cities, master


cities, master = load_data()

# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .main {
        background-color: #F8F9F7;
    }

    h1 {
        color: #173D38;
        font-size: 42px !important;
    }

    h2, h3 {
        color: #24594E;
    }

    .subtitle {
        color: #66736D;
        font-size: 18px;
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("🇪🇸 Where Should You Live in Spain?")

st.markdown(
    '<p class="subtitle">Discover the Spanish city that best '
    'matches your priorities, lifestyle, and budget.</p>',
    unsafe_allow_html=True
)

st.divider()

# --------------------------------------------------
# DATA CONNECTION CHECK
# --------------------------------------------------

st.subheader("Your Spanish City Database")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Cities", len(cities))

with col2:
    st.metric(
        "Cities with Coordinates",
        cities["Latitude"].notna().sum()
    )

with col3:
    st.metric(
        "Ranked Cities",
        cities["Overall_Rank"].notna().sum()
    )

st.success("All datasets loaded successfully!")

# --------------------------------------------------
# MAP PLACEHOLDER
# --------------------------------------------------

st.divider()


st.header("Explore Spanish Cities")

st.write(
    "Explore 112 Spanish cities and hover over a marker "
    "to discover more about each city."
)

# Prepare map data
map_data = cities.dropna(
    subset=["Latitude", "Longitude"]
).copy()

# Create interactive map

fig = px.scatter_mapbox(
    map_data,
    lat="Latitude",
    lon="Longitude",
    color="Overall_Score",
    color_continuous_scale="Viridis",
    hover_name="City",
    hover_data={
        "Overall_Rank": True,
        "Overall_Score": ":.2f",
        "Affordability_Score": ":.2f",
        "Employment_Score": ":.2f",
        "Quality of Life_Score": ":.2f",
        "Latitude": False,
        "Longitude": False
    },
    zoom=4.8,
    center={"lat": 40.0, "lon": -3.5},
    height=650,
    mapbox_style="open-street-map",
    size_max=14,
    labels={
        "Overall_Rank": "Rank",
        "Overall_Score": "Overall Score",
        "Affordability_Score": "Affordability",
        "Employment_Score": "Employment",
        "Quality of Life_Score": "Quality of Life"
    },
    custom_data=["Overall_Rank"]
)

fig.update_traces(
    marker={"size": 11, "opacity": 0.85},
    hovertemplate=(
        "<b>%{hovertext}</b><br>"
        "Rank: %{customdata[0]}<br>"
        "Overall Score: %{marker.color:.2f}"
        "<extra></extra>"
    )
)

fig.update_layout(
    margin={"r": 0, "t": 10, "l": 0, "b": 0},
    coloraxis_colorbar_title="Overall Score"
)


fig.update_layout(
    margin={"r": 0, "t": 10, "l": 0, "b": 0},
    coloraxis_colorbar_title="Overall Score"
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# --------------------------------------------------
# RECOMMENDATIONS PLACEHOLDER
# --------------------------------------------------

st.header("Your Personalized Recommendations")
st.info("Your customized city rankings will go here.")

st.divider()

st.caption(
    "Data source: Instituto Nacional de Estadística (INE) | "
    "Developed as a Data Analytics Senior Capstone Project"
)
