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
# PERSONALIZED SCORING FUNCTION
# --------------------------------------------------

def calculate_personalized_scores(cities, affordability_weight,
                                  employment_weight, qol_weight):

    results = cities.copy()

    # Normalize category weights
    total_weight = (
        affordability_weight
        + employment_weight
        + qol_weight
    )

    if total_weight == 0:
        return results

    affordability_weight /= total_weight
    employment_weight /= total_weight
    qol_weight /= total_weight

    # Recalculate overall score using existing category scores
    results["Personalized_Score"] = (
        results["Affordability_Score"] * affordability_weight
        + results["Employment_Score"] * employment_weight
        + results["Quality of Life_Score"] * qol_weight
    )

    # Only rank cities with all three category scores
    valid_scores = (
        results["Affordability_Score"].notna()
        & results["Employment_Score"].notna()
        & results["Quality of Life_Score"].notna()
    )

    results["Personalized_Score"] = (
        results["Personalized_Score"].where(valid_scores)
    )

    results["Personalized_Rank"] = (
        results["Personalized_Score"]
        .rank(method="min", ascending=False)
    )

    return results.sort_values(
        "Personalized_Score",
        ascending=False
    )

# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
    /* Main background */
    .stApp {
        background-color: #F7F5EF;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    /* Headings */
    h1, h2, h3 {
        color: #17483D !important;
    }

    /* General text */
    p, label, span {
        color: #34443D;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E7E2D8;
        padding: 18px;
        border-radius: 12px;
    }

    [data-testid="stMetricLabel"] {
        color: #52635B !important;
    }

    [data-testid="stMetricValue"] {
        color: #17483D !important;
    }

    /* Buttons */
    .stButton button {
        background-color: #24594E !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px !important;
    }

    .stButton button p,
    .stButton button span {
        color: #FFFFFF !important;
    }

    .stButton button:hover {
        background-color: #C47758 !important;
    }

    /* Dropdowns and multiselects */
    div[data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        border-color: #D9D2C5 !important;
        color: #34443D !important;
    }

    div[data-baseweb="select"] input {
        color: #34443D !important;
    }

    div[data-baseweb="select"] span {
        color: #34443D !important;
    }

    /* Dropdown menus */
    div[data-baseweb="popover"] {
        background-color: #FFFFFF !important;
    }

    div[data-baseweb="menu"] {
        background-color: #FFFFFF !important;
    }

    div[data-baseweb="menu"] * {
        color: #34443D !important;
    }

    /* Expanders */
    [data-testid="stExpander"] {
        background-color: #FFFFFF;
        border: 1px solid #E7E2D8;
        border-radius: 10px;
    }

    [data-testid="stExpander"] summary {
        color: #17483D !important;
    }

    /* Alerts */
    [data-testid="stAlert"] p {
        color: #17483D !important;
    }

    /* Dividers */
    hr {
        border-color: #DED8CC;
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# HOMEPAGE BANNER AND INTRODUCTION
# --------------------------------------------------

banner_path = Path(__file__).resolve().parent / "assets" / "spain_banner.jpg"

st.image(
    str(banner_path),
    use_container_width=True
)

st.title("Where Should You Live in Spain?")

st.markdown(
    '<p class="subtitle">Discover the Spanish city that best '
    'matches your priorities, lifestyle, and budget.</p>',
    unsafe_allow_html=True
)


# --------------------------------------------------
# CITY DATABASE OVERVIEW
# --------------------------------------------------

st.subheader("Your Spanish City Database")

col1, col2 = st.columns(2)

with col1:
    st.metric("Cities Analyzed", len(cities))

with col2:
    st.metric(
        "Cities Ranked",
        cities["Overall_Rank"].notna().sum()
    )

st.divider()


# --------------------------------------------------
# EXPLORE THE DASHBOARD
# --------------------------------------------------

st.header("Explore the Dashboard")

col1, col2, col3 = st.columns(3)

with col1:
    with st.container(border=True):
        st.markdown("### City Profiles")
        st.write(
            "Explore individual cities and their economic, "
            "social, and quality-of-life indicators."
        )

with col2:
    with st.container(border=True):
        st.markdown("### City Comparison")
        st.write(
            "Compare Spanish cities side by side using "
            "category scores and individual indicators."
        )

with col3:
    with st.container(border=True):
        st.markdown("### Personalized Rankings")
        st.write(
            "Discover which cities best match your "
            "individual priorities."
        )


st.divider()


# --------------------------------------------------
# PERSONALIZED RECOMMENDATIONS
# --------------------------------------------------

st.header("Find Your Ideal Spanish City")

st.write(
    "Personalize your city rankings by choosing which factors "
    "matter most to you."
)

st.subheader("Set Your Priorities")

st.caption(
    "Distribute 100 percentage points across the three categories. "
    "A higher percentage gives that category more influence "
    "on your personalized rankings."
)

col1, col2, col3 = st.columns(3)

with col1:
    affordability_weight = st.slider(
        "Affordability",
        min_value=0,
        max_value=100,
        value=40,
        step=5,
        help="How important are income, rent, and housing prices?"
    )

with col2:
    employment_weight = st.slider(
        "Employment",
        min_value=0,
        max_value=100,
        value=30,
        step=5,
        help="How important are employment and economic opportunities?"
    )

with col3:
    qol_weight = st.slider(
        "Quality of Life",
        min_value=0,
        max_value=100,
        value=30,
        step=5,
        help="How important are transportation, green space, life expectancy, and safety?"
    )

# display total weight
total_weight = (
    affordability_weight
    + employment_weight
    + qol_weight
)

st.write(f"**Total allocation: {total_weight}%**")

if total_weight != 100:
    st.warning(
        "Your preferences must add up to 100%. "
        "Adjust the sliders to continue."
    )

else:
    # Calculate personalized rankings
    personalized_cities = calculate_personalized_scores(
        cities,
        affordability_weight,
        employment_weight,
        qol_weight
    )

    st.success("Your personalized rankings are ready!")


# --------------------------------------------------
# MAP
# --------------------------------------------------

st.divider()


st.header("Explore Spanish Cities")

st.write(
    "Explore 112 Spanish cities and hover over a marker "
    "to discover more about each city."
)

st.caption(
    "Larger markers highlight the top five cities for "
    "your selected metric. Hover over a marker to see its score and ranking."
)

#  map display
map_metric = st.selectbox(
    "Color cities by:",
    [
        "Personalized Score",
        "Affordability",
        "Employment",
        "Quality of Life"
    ]
)

# select the score used to color the map
metric_columns = {
    "Personalized Score": "Personalized_Score",
    "Affordability": "Affordability_Score",
    "Employment": "Employment_Score",
    "Quality of Life": "Quality of Life_Score"
}

map_score_column = metric_columns[map_metric]
map_score_label = map_metric

map_data = personalized_cities.dropna(
    subset=["Latitude", "Longitude", map_score_column]
).copy()

# Calculate rank based on the selected metric
map_data["Selected_Metric_Rank"] = (
    map_data[map_score_column]
    .rank(method="min", ascending=False)
)

map_rank_column = "Selected_Metric_Rank"

# Create interactive map

fig = px.scatter_mapbox(
    map_data,
    lat="Latitude",
    lon="Longitude",
    color=map_score_column,
    color_continuous_scale=[
    [0.0, "#F0D7C9"],
    [0.25, "#D99C7E"],
    [0.50, "#BC7058"],
    [0.75, "#91483D"],
    [1.0, "#592B35"]
],
    hover_name="City",
    hover_data={
    map_rank_column: True,
    map_score_column: ":.2f",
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
    map_rank_column: "Selected Metric Rank",
    map_score_column: map_score_label,
    "Affordability_Score": "Affordability",
    "Employment_Score": "Employment",
    "Quality of Life_Score": "Quality of Life"
},
    custom_data=[map_rank_column]
)
fig.update_layout(
    paper_bgcolor="#F7F5EF",
    plot_bgcolor="#F7F5EF",
    font_color="#34443D"
)
fig.update_traces(
    marker={
        "size": [
            12 if rank <= 5 else 9
            for rank in map_data[map_rank_column]
        ],
        "opacity": 0.85
    },
    customdata=map_data[[map_rank_column]].to_numpy(),
    hovertemplate=(
        "<b>%{hovertext}</b><br>"
        "Selected Metric Rank: %{customdata[0]}<br>"
        f"{map_score_label}: %{{marker.color:.2f}}"
        "<extra></extra>"
    )
)

st.plotly_chart(
    fig,
    use_container_width=True
)

    
# --------------------------------------------------
# RECOMMENDATION CARDS
# --------------------------------------------------

st.subheader("Your Top 10 Recommended Cities")

top_cities = personalized_cities.dropna(
    subset=["Personalized_Score"]
).head(10)

for _, city in top_cities.iterrows():

    rank = int(city["Personalized_Rank"])

    with st.container(border=True):

        # city heading
        col1, col2 = st.columns([4, 1])

        with col1:
            st.subheader(f"#{rank}  {city['City']}")

        with col2:
            st.metric(
                "Your Score",
                f"{city['Personalized_Score']:.2f}"
            )

        # category scores
        score1, score2, score3 = st.columns(3)

        with score1:
            st.metric(
                "Affordability",
                f"{city['Affordability_Score']:.1f}/100"
            )

        with score2:
            st.metric(
                "Employment",
                f"{city['Employment_Score']:.1f}/100"
            )

        with score3:
            st.metric(
                "Quality of Life",
                f"{city['Quality of Life_Score']:.1f}/100"
            )
                    # View detailed city profile
        if st.button(
            "View City Profile",
            key=f"profile_{city['City']}"
        ):
            st.session_state["selected_city"] = city["City"]
            st.switch_page("pages/1_City_Profile.py")

# --------------------------------------------------
# DETAILED RANKING TABLE
# --------------------------------------------------

with st.expander("View detailed rankings and scores"):

        st.dataframe(
        top_cities[
            [
                "Personalized_Rank",
                "City",
                "Personalized_Score",
                "Affordability_Score",
                "Employment_Score",
                "Quality of Life_Score"
            ]
        ].rename(columns={
            "Personalized_Rank": "Rank",
            "Personalized_Score": "Your Score",
            "Affordability_Score": "Affordability",
            "Employment_Score": "Employment",
            "Quality of Life_Score": "Quality of Life"
        }).round(2),
        hide_index=True,
        use_container_width=True,
    )
