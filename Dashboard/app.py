
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="Where Should You Live in Spain?",
    page_icon="🇪🇸",
    layout="wide"
)

# Custom styling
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

# Header
st.title("🇪🇸 Where Should You Live in Spain?")

st.markdown(
    '<p class="subtitle">Discover the Spanish city that best matches '
    'your priorities, lifestyle, and budget.</p>',
    unsafe_allow_html=True
)

st.divider()

# Introduction
st.subheader("Find Your Ideal Spanish City")

st.write(
    """
    Spain offers a wide range of cities, each with its own combination
    of affordability, employment opportunities, and quality of life.

    This interactive tool uses data from Spain's National Statistics
    Institute (INE) to help you explore and compare 112 Spanish cities.
    Adjust your priorities, explore the map, and discover which cities
    best match your preferences.
    """
)

# Placeholder sections
st.divider()

st.header("Explore Spanish Cities")
st.info("Our interactive map will go here.")

st.header("Your Personalized Recommendations")
st.info("Your customized city rankings will go here.")

st.divider()

st.caption(
    "Data source: Instituto Nacional de Estadística (INE) | "
    "Developed as a Data Analytics Senior Capstone Project"
)
