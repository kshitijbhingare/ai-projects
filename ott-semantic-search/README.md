# OTT Semantic Search (with Explanations)

A small semantic search engine for an OTT content catalogue using:

- OpenAI embeddings (`text-embedding-3-small`)
- Cosine similarity over a small catalogue (`data.csv`)
- Streamlit UI for search + filters
- GPT-4o-mini explanations for “why this result was recommended”

## 1. Problem

Traditional search over OTT catalogues is usually keyword-based and ignores intent, mood, and context.  
This demo shows how to:

- Search content semantically (e.g. "light Arabic family comedy to watch after work")
- Apply simple metadata filters (language, duration)
- Provide short natural language explanations per result

## 2. How it works

- `data.csv` – mock OTT catalogue with title, genre, language, country, duration, tags, description.
- `engine.py`:
  - Builds a document string for each title.
  - Creates embeddings with `text-embedding-3-small`.
  - Stores them in a NumPy index.
  - Computes cosine similarity for queries.
  - Generates explanations via `generate_explanation()`.
- `app.py`:
  - Streamlit UI for query, filters, and number of results.
  - Displays ranked results with metadata and semantic score.
  - Uses an expander to show “💡 Why this was recommended”.

## 3. Running the app

From the project root:

```bash
# Activate venv from ai-learning root if not already
cd /Users/kshitijb/Desktop/ai-learning
source venv/bin/activate

cd ott-semantic-search
streamlit run app.py
