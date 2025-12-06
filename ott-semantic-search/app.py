import os

import streamlit as st

from engine import load_catalog, build_index, semantic_search

from engine import generate_explanation

st.set_page_config(page_title="OTT Semantic Search", page_icon="🎬")

st.title("🎬 OTT Semantic Search (Semantic + Metadata)")
st.write(
    "Search across a small OTT catalogue using semantic search over titles, tags and descriptions."
)

@st.cache_resource
def get_data_and_index():
    df = load_catalog("data.csv")
    index = build_index(df)
    return df, index

df, index = get_data_and_index()

st.sidebar.header("Filters")

# Language filter
languages = sorted(df["language"].unique().tolist())
selected_language = st.sidebar.selectbox(
    "Language filter", options=["Any"] + languages, index=0
)

# Duration filter
min_duration = int(df["duration_minutes"].min())
max_duration = int(df["duration_minutes"].max())

max_user_duration = st.sidebar.slider(
    "Maximum duration (minutes)", min_duration, max_duration, max_duration
)

st.write("### Enter your search query")
query = st.text_input(
    "Describe what you want to watch:",
    placeholder="Example: light Arabic family comedy to watch after work",
)

top_k = st.slider("Number of results", 1, 10, 5)

if st.button("Search"):
    if not query.strip():
        st.error("Please enter a query before searching.")
    else:
        with st.spinner("Searching semantically across the catalogue..."):
            results, sims = semantic_search(query, df, index, top_k=top_k)

            # Apply filters AFTER ranking
            if selected_language != "Any":
                results = results[results["language"] == selected_language]

            results = results[
                results["duration_minutes"] <= max_user_duration
            ]

            if results.empty:
                st.warning("No results found with the current filters.")
            else:
                st.write(f"### Results for: “{query}”")
                for _, row in results.iterrows():
                   st.subheader(f"{row['title']} ({row['genre']})")
                   st.caption(
                       f"{row['language']} • {row['country']} • {row['duration_minutes']} min"
                  )
                   st.write(row["description"])
                   st.write(f"**Tags:** {row['tags']}")
                   st.write(f"**Semantic score:** {row['score']:.3f}")

                   # 🔥 LLM-generated explanation
                   with st.expander("💡 Why this was recommended"):
                        explanation = generate_explanation(query, row.to_dict())
                        st.write(explanation)

                   st.markdown("---")
