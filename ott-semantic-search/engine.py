import os
from typing import List, Tuple

import numpy as np
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

# Load API key from parent .env
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("OPENAI_API_KEY not found in .env")

client = OpenAI(api_key=api_key)

EMBEDDING_MODEL = "text-embedding-3-small"


def load_catalog(csv_path: str = "data.csv") -> pd.DataFrame:
    df = df = pd.read_csv(csv_path)
    # Build a "document" field we will embed
    df["document"] = df.apply(
        lambda row: f"{row['title']} | {row['genre']} | {row['language']} | {row['country']} | {row['tags']} | {row['description']}",
        axis=1,
    )
    return df


def get_embedding(text: str) -> List[float]:
    text = text.replace("\n", " ")
    resp = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=[text],
    )
    return resp.data[0].embedding

def build_index(df: pd.DataFrame) -> np.ndarray:
    if "embedding" not in df.columns:
        df["embedding"] = df["document"].apply(get_embedding)
    # Convert list-of-lists to 2D numpy array (N, D)
    index = np.vstack(df["embedding"].values).astype(np.float32)
    return index


def semantic_search(
    query: str, df: pd.DataFrame, index: np.ndarray, top_k: int = 5
) -> Tuple[pd.DataFrame, np.ndarray]:
    query_emb = np.array(get_embedding(query), dtype=np.float32)  # (D,)

    # Ensure index is float32
    index_float = index.astype(np.float32)  # (N, D)

    # Compute cosine similarity safely
    dot_products = index_float @ query_emb  # (N,)
    index_norms = np.linalg.norm(index_float, axis=1)  # (N,)
    query_norm = np.linalg.norm(query_emb)  # scalar

    # Avoid division by zero
    denom = index_norms * query_norm
    denom = np.where(denom == 0, 1e-8, denom)

    sims = dot_products / denom  # (N,)

    # Attach scores and return top_k
    df = df.copy()
    df["score"] = sims
    results = df.sort_values("score", ascending=False).head(top_k).copy()
    return results, sims


def generate_explanation(query: str, item: dict) -> str:
    prompt = f"""
You are an OTT recommendation explanation engine.

User query: "{query}"

Content item:
Title: {item['title']}
Genre: {item['genre']}
Language: {item['language']}
Country: {item['country']}
Duration: {item['duration_minutes']} minutes
Tags: {item['tags']}
Description: {item['description']}

Explain briefly (2-3 sentences max) *why this item matches the user's query*. 
Be specific. Avoid generic statements.
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You produce short, clear explanations."},
            {"role": "user", "content": prompt},
        ],
    )

    return response.choices[0].message.content.strip()

