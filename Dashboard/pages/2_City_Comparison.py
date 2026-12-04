
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# --------------------------------------------------
# PAGE SETUP
# --------------------------------------------------

st.set_page_config(
    page_title="City Comparison",
    page_icon="🇪🇸",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "Data" / "Clean"

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data():
    master = pd.read_csv(DATA_DIR / "master_city_data.csv")
    scores = pd.read_csv(DATA_DIR / "city_scores_final.csv")

    return master, scores


master, scores = load_data()

# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.title("Compare Spanish Cities")

st.write(
    "Compare Spanish cities side by side to understand "
    "how they differ in affordability, employment, "
    "and quality of life."
)

st.divider()

# --------------------------------------------------
# QUICK NAVIGATION
# --------------------------------------------------

st.subheader("Explore the Comparison")

nav_options = [
    "City Selection",
    "Overall Performance",
    "Personalized Comparison",
    "Category Score Chart",
    "Individual Indicators"
]

selected_section = st.radio(
    "Jump to section:",
    nav_options,
    horizontal=True,
    label_visibility="collapsed"
)

section_links = {
    "City Selection": "city-selection",
    "Overall Performance": "overall-performance",
    "Personalized Comparison": "personalized-comparison",
    "Category Score Chart": "category-chart",
    "Individual Indicators": "individual-indicators"
}

st.markdown(
    f"[Go to {selected_section}](#{section_links[selected_section]})"
)

st.divider()

# --------------------------------------------------
# SELECT CITIES
# --------------------------------------------------
st.markdown('<div id="city-selection"></div>', unsafe_allow_html=True)
st.subheader("Choose Cities to Compare")

city_options = sorted(master["City"].dropna().unique())

selected_cities = st.multiselect(
    "Select two or three cities:",
    options=city_options,
    default=city_options[:2],
    max_selections=3,
    placeholder="Choose Spanish cities..."
)

if len(selected_cities) < 2:
    st.info("Please select at least two cities to begin comparing.")

else:
    comparison = scores[
        scores["City"].isin(selected_cities)
    ].copy()

    comparison = comparison.set_index("City").loc[selected_cities].reset_index()

    st.write(f"Comparing {len(selected_cities)} cities.")


    # --------------------------------------------------
    # PERSONALIZED COMPARISON
    # --------------------------------------------------

    st.divider()
    st.markdown('<div id="personalized-comparison"></div>', unsafe_allow_html=True)
    st.subheader("Customize Your Comparison")

    st.write(
        "Adjust the importance of each category to see "
        "how your preferences affect the cities."
    )

    weight1, weight2, weight3 = st.columns(3)

    with weight1:
        affordability_weight = st.slider(
            "Affordability (%)", 0, 100, 40, 5
        )

    with weight2:
        employment_weight = st.slider(
            "Employment (%)", 0, 100, 30, 5
        )

    with weight3:
        qol_weight = st.slider(
            "Quality of Life (%)", 0, 100, 30, 5
        )

    total_weight = (
        affordability_weight
        + employment_weight
        + qol_weight
    )

    st.write(f"Total preference weight: {total_weight}%")

    if total_weight != 100:
        st.warning("Your weights must add up to 100%.")

    else:
        comparison["Personalized_Score"] = (
            comparison["Affordability_Score"] * affordability_weight / 100
            + comparison["Employment_Score"] * employment_weight / 100
            + comparison["Quality of Life_Score"] * qol_weight / 100
        )

        valid_scores = comparison[
            [
                "Affordability_Score",
                "Employment_Score",
                "Quality of Life_Score"
            ]
        ].notna().all(axis=1)

        comparison.loc[
            ~valid_scores, "Personalized_Score"
        ] = float("nan")

        st.subheader("Personalized City Rankings")

        personalized_comparison = comparison.dropna(
            subset=["Personalized_Score"]
        ).sort_values(
            "Personalized_Score",
            ascending=False
        )

        for rank, (_, city) in enumerate(
            personalized_comparison.iterrows(), start=1
        ):
            st.write(
                f"**#{rank} {city['City']}** — "
                f"{city['Personalized_Score']:.2f}/100"
            )


        # Visualize personalized rankings
        if not personalized_comparison.empty:

            st.subheader("Personalized Score Comparison")

            fig = px.bar(
                personalized_comparison,
                x="City",
                y="Personalized_Score",
                color="City",
                text_auto=".2f",
                title="How Your Preferences Rank These Cities",
                labels={
                    "Personalized_Score": "Personalized Score",
                    "City": "City"
                },
                range_y=[0, 100]
            )

            fig.update_layout(
    template="plotly_white",
    paper_bgcolor="#F7F5EF",
    plot_bgcolor="#FFFFFF",
    font_color="#34443D",
    height=450,
    showlegend=False,
    yaxis_title="Personalized Score (0–100)"
)
            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # --------------------------------------------------
    # CATEGORY SCORE COMPARISON
    # --------------------------------------------------

    st.divider()
    st.markdown('<div id="overall-performance"></div>', unsafe_allow_html=True)
    st.subheader("Overall Performance")

    comparison_columns = st.columns(len(selected_cities))

    for column, city_name in zip(comparison_columns, selected_cities):

        city_row = comparison[
            comparison["City"] == city_name
        ].iloc[0]

        with column:
            st.markdown(f"### {city_name}")

            st.metric(
                "Overall Score",
                f"{city_row['Overall_Score']:.2f}"
                if pd.notna(city_row["Overall_Score"])
                else "N/A"
            )

            st.metric(
                "Affordability",
                f"{city_row['Affordability_Score']:.1f}/100"
                if pd.notna(city_row["Affordability_Score"])
                else "N/A"
            )

            st.metric(
                "Employment",
                f"{city_row['Employment_Score']:.1f}/100"
                if pd.notna(city_row["Employment_Score"])
                else "N/A"
            )

            st.metric(
                "Quality of Life",
                f"{city_row['Quality of Life_Score']:.1f}/100"
                if pd.notna(city_row["Quality of Life_Score"])
                else "N/A"
            )

    # --------------------------------------------------
    # VISUAL SCORE COMPARISON
    # --------------------------------------------------

    st.divider()
    st.markdown('<div id="category-chart"></div>', unsafe_allow_html=True)
    st.subheader("Compare Category Scores")

    chart_data = comparison[
        [
            "City",
            "Affordability_Score",
            "Employment_Score",
            "Quality of Life_Score"
        ]
    ].melt(
        id_vars="City",
        var_name="Category",
        value_name="Score"
    )

    chart_data["Category"] = chart_data["Category"].replace({
        "Affordability_Score": "Affordability",
        "Employment_Score": "Employment",
        "Quality of Life_Score": "Quality of Life"
    })

    fig = px.bar(
        chart_data,
        x="Category",
        y="Score",
        color="City",
        barmode="group",
        text_auto=".1f",
        title="Category Score Comparison",
        labels={
            "Score": "Score (0–100)",
            "Category": "Category",
            "City": "City"
        },
        range_y=[0, 100]
    )

    fig.update_layout(
    template="plotly_white",
    paper_bgcolor="#F7F5EF",
    plot_bgcolor="#FFFFFF",
    font_color="#34443D",
    height=500,
    legend_title="City",
    yaxis_title="Score (0–100)"
)

    st.plotly_chart(fig, use_container_width=True)

    # --------------------------------------------------
    # DETAILED INDICATOR COMPARISON
    # --------------------------------------------------

    st.divider()
    st.markdown('<div id="individual-indicators"></div>', unsafe_allow_html=True)
    st.header("Compare Individual Indicators")

    st.write(
        "Look beyond the category scores to see how cities "
        "compare across the individual measures used in the model."
    )

    # Indicator names and their corresponding dataset columns
    indicator_groups = {
        "Affordability": {
            "Disposable Annual Income per Person": (
                "Average disposable annual income per person (Euros)_Average",
                "€",
                0
            ),
            "Average Monthly Rent": (
                "Average monthly rent (Euros)_Average",
                "€",
                2
            ),
            "Average Home Price": (
                "Average home price (Euros)_Average",
                "€",
                0
            )
        },

        "Employment": {
            "Employment Ratio": (
                "Ratio of employed between 20-64 to economically active population (percentage)_Average",
                "%",
                1
            ),
            "Economic Activity Rate": (
                "Economic activity rate (Percentage)_Average",
                "%",
                1
            ),
            "Higher Education Attainment": (
                "Proportion of population aged 25-64 with ISCED level 5, 6, 7 or 8 as the highest level of education (percentage)_Average",
                "%",
                1
            )
        },

        "Quality of Life": {
            "Average Commute Time": (
                "Average time of journey to work (minutes)_Average",
                " minutes",
                1
            ),
            "Public Transportation Commute": (
                "Percentage of commutes to work by public transport (%)_Average",
                "%",
                1
            ),
            "Walking Commute": (
                "Proportion of journeys to work by foot (percentage)_Average",
                "%",
                1
            ),
            "Urban Green Space": (
                "Land use (%): Urban green space, sports and leisure facilities_Average",
                "%",
                2
            ),
            "Life Expectancy": (
                "Life expectancy at birth (years)_Average",
                " years",
                1
            ),
            "Crime Rate": (
                "Total criminal offences (Per 1000 people)_Average",
                " per 1,000 people",
                1
            )
        }
    }

    # Display each category as a separate comparison table
    for category, indicators in indicator_groups.items():

        with st.expander(category, expanded=False):

            table_data = {}

            for city_name in selected_cities:

                city_row = comparison[
                    comparison["City"] == city_name
                ].iloc[0]

                city_values = []

                for indicator_name, details in indicators.items():

                    column_name, unit, decimals = details
                    value = city_row[column_name]

                    if pd.notna(value):
                        formatted_value = (
                            f"{value:,.{decimals}f}{unit}"
                        )
                    else:
                        formatted_value = "Not available"

                    city_values.append(formatted_value)

                table_data[city_name] = city_values

            indicator_table = pd.DataFrame(
                table_data,
                index=list(indicators.keys())
            )

            indicator_table.index.name = "Indicator"

            st.dataframe(
    indicator_table,
    use_container_width=True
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

       /* Selected city tags in multiselect */
div[data-baseweb="tag"] {
    background-color: #24594E !important;
    color: #FFFFFF !important;
}

div[data-baseweb="tag"] *,
div[data-baseweb="tag"] span,
div[data-baseweb="tag"] p {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

div[data-baseweb="tag"] svg {
    fill: #FFFFFF !important;
    color: #FFFFFF !important;
}

div[data-baseweb="tag"] svg path {
    fill: #FFFFFF !important;
    stroke: #FFFFFF !important;
}
/* Force white text inside selected city labels */
[data-baseweb="tag"] {
    background: #24594E !important;
}

[data-baseweb="tag"] span,
[data-baseweb="tag"] div,
[data-baseweb="tag"] p {
    color: white !important;
    -webkit-text-fill-color: white !important;
}
</style>
""", unsafe_allow_html=True)