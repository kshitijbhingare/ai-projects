from engine import load_catalog, build_index, semantic_search

if __name__ == "__main__":
    df = load_catalog("data.csv")
    index = build_index(df)

    query = "light Arabic family comedy to watch after work"
    results, _ = semantic_search(query, df, index, top_k=5)

    print("Query:", query)
    print("\nTop results:")
    for _, row in results.iterrows():
        print(f"- {row['title']} ({row['genre']}, {row['language']}, {row['duration_minutes']} min) | score={row['score']:.3f}")
