import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Zomato Bengaluru Analytics",
    page_icon="🍽️",
    layout="wide",
)

ZOMATO_RED = "#CB202D"
PLOTLY_TEMPLATE = "plotly_white"

@st.cache_data
from pathlib import Path

def load_data():
    here = Path(__file__).parent
    csv_path = here.parent / "Data" / "clean" / "zomato_clean.csv"
    df = pd.read_csv(csv_path)
    for c in ["online_order", "book_table"]:
        if c in df.columns:
            df[c] = df[c].astype(bool)
    return df

df = load_data()

st.sidebar.title("🍽️ Filters")

locations = st.sidebar.multiselect(
    "Location", sorted(df["location"].dropna().unique()), default=None
)
cuisines = st.sidebar.multiselect(
    "Primary cuisine", sorted(df["primary_cuisine"].dropna().unique()), default=None
)
price_segments = st.sidebar.multiselect(
    "Price segment",
    ["Budget", "Mid-range", "Premium", "Luxury"],
    default=None,
)
online_only = st.sidebar.checkbox("Online order only", value=False)

f = df.copy()
if locations:        f = f[f["location"].isin(locations)]
if cuisines:         f = f[f["primary_cuisine"].isin(cuisines)]
if price_segments:   f = f[f["price_segment"].isin(price_segments)]
if online_only:      f = f[f["online_order"] == True]

st.sidebar.markdown(f"**{len(f):,} restaurants** in current view")

st.title("🍽️ Zomato Bengaluru Restaurant Analytics")
st.caption("End-to-end analysis of restaurants in Bengaluru. Filters in the sidebar apply across all tabs.")

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📊 Overview", "🍛 Cuisine", "📍 Location", "🛒 Online vs Dine-in", "💡 Recommendations"]
)

with tab1:
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total restaurants", f"{len(f):,}")
    c2.metric("Avg rating", f"{f['rating'].mean():.2f}")
    c3.metric("Avg cost (₹)", f"{f['cost_for_two'].mean():,.0f}")
    c4.metric("% online order", f"{f['online_order'].mean()*100:.1f}%")
    c5.metric("% book table",   f"{f['book_table'].mean()*100:.1f}%")

    st.markdown("---")
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("Price segment mix")
        price_mix = f["price_segment"].value_counts().reset_index()
        price_mix.columns = ["price_segment", "n"]
        fig = px.pie(price_mix, names="price_segment", values="n", hole=0.5,
                     color_discrete_sequence=px.colors.sequential.Reds_r,
                     template=PLOTLY_TEMPLATE)
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        st.subheader("Rating distribution")
        rating_dist = f["rating_segment"].value_counts().reindex(
            ["Poor", "Average", "Good", "Excellent"]
        ).reset_index()
        rating_dist.columns = ["rating_segment", "n"]
        fig = px.bar(rating_dist, x="rating_segment", y="n",
                     color="rating_segment",
                     color_discrete_sequence=px.colors.sequential.Reds,
                     template=PLOTLY_TEMPLATE)
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top 10 locations by restaurant count")
    top_loc = (f.groupby("location")
                 .agg(n=("name", "count"), avg_rating=("rating", "mean"))
                 .sort_values("n", ascending=False).head(10).reset_index())
    fig = px.bar(top_loc, x="n", y="location", orientation="h",
                 color="avg_rating", color_continuous_scale="Reds",
                 template=PLOTLY_TEMPLATE)
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.subheader("Restaurants by cuisine (treemap)")
    cuisine_counts = f["primary_cuisine"].value_counts().head(25).reset_index()
    cuisine_counts.columns = ["primary_cuisine", "n"]
    fig = px.treemap(cuisine_counts, path=["primary_cuisine"], values="n",
                     color="n", color_continuous_scale="Reds",
                     template=PLOTLY_TEMPLATE)
    st.plotly_chart(fig, use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Top 10 cuisines by avg rating (≥100 places)")
        cuisine_rank = (f.groupby("primary_cuisine")
                          .agg(n=("name", "count"), avg_rating=("rating", "mean"))
                          .query("n >= 100")
                          .sort_values("avg_rating", ascending=False).head(10)
                          .reset_index())
        fig = px.bar(cuisine_rank, x="avg_rating", y="primary_cuisine",
                     orientation="h", color="avg_rating",
                     color_continuous_scale="Reds", template=PLOTLY_TEMPLATE)
        fig.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        st.subheader("Cost vs rating per cuisine")
        scatter = (f.groupby("primary_cuisine")
                     .agg(avg_cost=("cost_for_two", "mean"),
                          avg_rating=("rating", "mean"),
                          n=("name", "count"))
                     .query("n >= 50").reset_index())
        fig = px.scatter(scatter, x="avg_cost", y="avg_rating", size="n",
                         hover_name="primary_cuisine",
                         color="avg_rating", color_continuous_scale="Reds",
                         template=PLOTLY_TEMPLATE)
        st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.subheader("Most expensive neighborhoods (Top 15)")
    expensive = (f.groupby("location")
                   .agg(avg_cost=("cost_for_two", "mean"),
                        n=("name", "count"),
                        avg_rating=("rating", "mean"))
                   .query("n >= 30")
                   .sort_values("avg_cost", ascending=False).head(15).reset_index())
    fig = px.bar(expensive, x="avg_cost", y="location", orientation="h",
                 color="avg_rating", color_continuous_scale="Reds",
                 template=PLOTLY_TEMPLATE)
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Location × price segment heatmap")
    pivot = (f.pivot_table(index="location", columns="price_segment",
                           values="name", aggfunc="count", fill_value=0))
    pivot = pivot.loc[pivot.sum(axis=1).sort_values(ascending=False).head(20).index]
    fig = px.imshow(pivot, color_continuous_scale="Reds", aspect="auto",
                    template=PLOTLY_TEMPLATE)
    st.plotly_chart(fig, use_container_width=True)

with tab4:
    c1, c2 = st.columns(2)
    c1.metric("Avg rating · Online order",
              f"{f[f['online_order']==True]['rating'].mean():.2f}")
    c2.metric("Avg rating · No online order",
              f"{f[f['online_order']==False]['rating'].mean():.2f}")

    st.subheader("Service mix vs avg rating")
    f_mix = f.copy()
    f_mix["service_mix"] = (
        f_mix["online_order"].map({True: "Online", False: ""})
        + " + "
        + f_mix["book_table"].map({True: "Booking", False: ""})
    ).str.strip(" +").replace("", "Neither")
    mix = (f_mix.groupby("service_mix")
                .agg(n=("name", "count"), avg_rating=("rating", "mean"))
                .sort_values("avg_rating", ascending=False).reset_index())
    fig = px.bar(mix, x="service_mix", y="avg_rating", color="avg_rating",
                 text="n", color_continuous_scale="Reds",
                 template=PLOTLY_TEMPLATE)
    st.plotly_chart(fig, use_container_width=True)

with tab5:
    st.subheader("Key insights for new restaurant entrants")
    st.markdown("""
- **Saturation hotspots** — Koramangala, BTM, and Whitefield lead the city in restaurant density. New entrants here face heavy competition.
- **Cuisine opportunity** — South Indian and Continental cuisines over-index on rating (~+0.3 vs city avg), suggesting under-saturation relative to demand.
- **Operational maturity matters** — Restaurants offering *both* online order **and** table booking rate significantly higher on average than those offering neither.
- **Pricing vs quality** — Premium pricing does not guarantee high ratings. ~20% of Premium/Luxury restaurants rate below 3.5, signalling a value-perception gap.
- **Untapped locations** — Several mid-density neighborhoods (e.g. JP Nagar, Indiranagar fringes) combine above-average ratings with moderate competition — strong candidates for new openings.
""")
    st.info("Filter the sidebar to drill down by location, cuisine, or price segment.")

st.markdown("---")
st.caption("Built by Ayush Jaggi · github.com/Ayush-Jaggi · Data: Zomato Bengaluru (Kaggle)")