
import streamlit as st
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Spanish City Profiles",
    page_icon="🇪🇸",
    layout="wide"
)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "Data" / "Clean"

@st.cache_data
def load_data():
    master = pd.read_csv(DATA_DIR / "master_city_data.csv")
    scores = pd.read_csv(DATA_DIR / "city_scores_final.csv")
    return master, scores

master, scores = load_data()

# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def get_value(row, column):
    value = row.get(column, None)

    if pd.isna(value):
        return "Not available"

    return value


def display_metric(label, value, prefix="", suffix="", decimals=1):

    if value == "Not available":
        st.metric(label, value)
    else:
        st.metric(
            label,
            f"{prefix}{value:,.{decimals}f}{suffix}"
        )


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.title("Explore Spanish Cities")

st.write(
    "Discover the economic, employment, and quality-of-life "
    "characteristics of cities across Spain."
)

st.divider()

# --------------------------------------------------
# CITY SELECTION
# --------------------------------------------------

city_names = sorted(master["City"].dropna().unique())

city_options = sorted(master["City"].dropna().unique())

default_city = st.session_state.get("selected_city", city_options[0])

default_index = (
    city_options.index(default_city)
    if default_city in city_options
    else 0
)

selected_city = st.selectbox(
    "Choose a city",
    city_options,
    index=default_index
)

city_data = master.loc[
    master["City"] == selected_city
].iloc[0]

score_match = scores.loc[
    scores["City"] == selected_city
]

st.header(selected_city)

if not score_match.empty:

    score_data = score_match.iloc[0]

    col1, col2, col3 = st.columns(3)

    with col1:
        display_metric(
            "Affordability Score",
            get_value(score_data, "Affordability_Score"),
            decimals=2
        )

    with col2:
        display_metric(
            "Employment Score",
            get_value(score_data, "Employment_Score"),
            decimals=2
        )

    with col3:
        display_metric(
            "Quality of Life Score",
            get_value(score_data, "Quality of Life_Score"),
            decimals=2
        )

else:
    st.info("Scoring information is unavailable for this city.")

st.divider()

# --------------------------------------------------
# AFFORDABILITY
# --------------------------------------------------

st.header("Affordability")

col1, col2, col3 = st.columns(3)

with col1:
    display_metric(
        "Disposable Annual Income",
        get_value(
            city_data,
            "Average disposable annual income per person (Euros)_Average"
        ),
        prefix="€"
    )

with col2:
    display_metric(
        "Average Monthly Rent",
        get_value(
            city_data,
            "Average monthly rent (Euros)_Average"
        ),
        prefix="€"
    )

with col3:
    display_metric(
        "Average Home Price",
        get_value(
            city_data,
            "Average home price (Euros)_Average"
        ),
        prefix="€"
    )

# --------------------------------------------------
# EMPLOYMENT
# --------------------------------------------------

st.divider()
st.header("Employment and Education")

col1, col2, col3 = st.columns(3)

with col1:
    display_metric(
        "Employment Ratio",
        get_value(
            city_data,
            "Ratio of employed between 20-64 to economically active population (percentage)_Average"
        ),
        suffix="%"
    )

with col2:
    display_metric(
        "Economic Activity Rate",
        get_value(
            city_data,
            "Economic activity rate (Percentage)_Average"
        ),
        suffix="%"
    )

with col3:
    display_metric(
        "Higher Education",
        get_value(
            city_data,
            "Proportion of population aged 25-64 with ISCED level 5, 6, 7 or 8 as the highest level of education (percentage)_Average"
        ),
        suffix="%"
    )

# --------------------------------------------------
# QUALITY OF LIFE
# --------------------------------------------------

st.divider()
st.header("Quality of Life")

col1, col2, col3 = st.columns(3)

with col1:
    display_metric(
        "Average Commute",
        get_value(
            city_data,
            "Average time of journey to work (minutes)_Average"
        ),
        suffix=" min"
    )

with col2:
    display_metric(
        "Public Transportation",
        get_value(
            city_data,
            "Percentage of commutes to work by public transport (%)_Average"
        ),
        suffix="%"
    )

with col3:
    display_metric(
        "Walking to Work",
        get_value(
            city_data,
            "Proportion of journeys to work by foot (percentage)_Average"
        ),
        suffix="%"
    )

col1, col2, col3 = st.columns(3)

with col1:
    display_metric(
        "Urban Green Space",
        get_value(
            city_data,
            "Land use (%): Urban green space, sports and leisure facilities_Average"
        ),
        suffix="%"
    )

with col2:
    display_metric(
        "Life Expectancy",
        get_value(
            city_data,
            "Life expectancy at birth (years)_Average"
        ),
        suffix=" years"
    )

with col3:
    display_metric(
        "Criminal Offences",
        get_value(
            city_data,
            "Total criminal offences (Per 1000 people)_Average"
        ),
        suffix=" per 1,000"
    )

# --------------------------------------------------
# TOURISM
# --------------------------------------------------

st.divider()
st.header("Tourism and Visitor Activity")

display_metric(
    "Annual Tourist Overnight Stays",
    get_value(
        city_data,
        "Number of annual tourist overnight stays (number)_Average"
    ),
    decimals=0
)

st.caption(
    "Tourism is provided for additional context and is not "
    "included in the personalized city recommendation score."
)

# --------------------------------------------------
# DATA SOURCE
# --------------------------------------------------

st.divider()

st.caption(
    "Source: Instituto Nacional de Estadística (INE). "
    "Values represent averages of available years in the source data."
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