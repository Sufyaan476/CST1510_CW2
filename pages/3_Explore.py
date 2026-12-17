import streamlit as st
import matplotlib.pyplot as plt
import pycountry
import plotly.express as px


from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Explore", layout="wide")
require_login()

st.title("Explore")
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

continent = st.sidebar.selectbox("Continent", sorted(df["continent"].dropna().unique()))
Choice = st.sidebar.selectbox("Measure", ["cases", "deaths"])
n = st.sidebar.slider("Top N", min_value=3, max_value=20)

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()


# ---------- 1. Add ISO-3 codes ----------
# Your file uses names like "UK", "UAE" and "S. Korea" that pycountry doesn't know
NAME_FIXES = {
    "UK": "GBR", "UAE": "ARE", "Turkey": "TUR", "Swaziland": "SWZ",
    "St. Barth": "BLM", "Sint Maarten": "SXM", "Saint Pierre Miquelon": "SPM",
    "Saint Martin": "MAF", "Saint Helena": "SHN", "S. Korea": "KOR",
    "N. Korea": "PRK", "Russia": "RUS", "Palestine": "PSE", "Micronesia": "FSM",
    "Macedonia": "MKD", "Libyan Arab Jamahiriya": "LBY", "DRC": "COD",
    "Caribbean Netherlands": "BES", "Brunei": "BRN", "Bosnia": "BIH",
}

def to_iso3(name):
    if name in NAME_FIXES:
        return NAME_FIXES[name]
    try:
        return pycountry.countries.lookup(name).alpha_3
    except LookupError:
        return None

df["code"] = df["country"].apply(to_iso3)

# ---------- 2. Metrics ----------
# Cruise ships (population 0, no code) drop out here
map_df = df[(df["population"] > 0) & (df["cases"] > 0) & df["code"].notna()].copy()
map_df["cases_per_100k"] = map_df["cases"] / map_df["population"] * 100_000
map_df["deaths_per_100k"] = map_df["deaths"] / map_df["population"] * 100_000
map_df["fatality_rate"] = map_df["deaths"] / map_df["cases"] * 100

metric_map = {
    "Cases per 100k": "cases_per_100k",
    "Deaths per 100k": "deaths_per_100k",
    "Fatality rate (%)": "fatality_rate",
    "Total cases": "cases",
    "Total deaths": "deaths",
}
choice = st.sidebar.selectbox("Metric", list(metric_map.keys()))
measure = metric_map[choice]

# ---------- 3. Map ----------
fig = px.choropleth(
    map_df,
    locations="code",
    locationmode="ISO-3",
    color=measure,
    hover_name="country",
    hover_data={
        "code": False,
        "continent": True,
        "cases": ":,",
        "deaths": ":,",
        "population": ":,",
        measure: ":.1f",
    },
    color_continuous_scale="YlOrRd",
    labels={measure: choice},
)

fig.update_geos(projection_type="natural earth", showframe=False)
fig.update_layout(
    margin=dict(l=0, r=0, t=0, b=0),
    coloraxis_colorbar=dict(title=choice),
)

st.plotly_chart(fig, use_container_width=True)

continent_df = df.groupby("continent")[["cases", "deaths"]].sum()
fig, (ax1, ax2) = plt.subplots(1,2, figsize=(10, 5))
continent_df["cases"].plot.pie(ax=ax1, autopct="%1.1f%%", ylabel="", title="Share of cases")
continent_df["deaths"].plot.pie(ax=ax2, autopct="%1.1f%%", ylabel="", title="Share of deaths")
st.pyplot(fig)

st.subheader(f"Top {n} countries in {continent} by {Choice.lower()}")
bar_df = df[df["continent"] == continent].nlargest(n, Choice)
st.bar_chart(bar_df, x="country", y=Choice, sort=f"-{Choice}")

line_df = df[df["continent"] == continent]
st.subheader(f"{Choice.lower()} vs Population for {continent}")
st.line_chart(line_df, x = "population", y=Choice, x_label="Population", y_label=Choice)
st.subheader(f"Deaths vs Cases for {continent}")
st.line_chart(line_df, x = "cases", y="deaths", x_label="Cases", y_label="Deaths")

