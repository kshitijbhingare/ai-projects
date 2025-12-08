# AI Projects – Kshitij Bhingare

This repo contains hands-on AI projects that combine **product thinking** with **real AI implementation**

## 🔹 Project 1 – AI Product Manager Agent

**Folder:** `ai-pm-agent`

A Streamlit app that turns a rough product idea into:

- PRD outline
- User stories
- Risks & assumptions
- RICE analysis

**Highlights:**

- Uses OpenAI (gpt-4o-mini) with carefully designed system prompts.
- Outputs clean, markdown-formatted PM artefacts.
- Download as `.md` for further editing.
- Includes a PRD for the tool itself and sample outputs in `/samples`.

**Use case:** Internal PM assistant + interview prep tool.

---

## 🔹 Project 2 – OTT Semantic Search with Explanations

**Folder:** `ott-semantic-search`

Semantic search engine over a small OTT catalogue using:

- `text-embedding-3-small` for embeddings
- Cosine similarity for ranking
- Streamlit UI with:
  - Query input
  - Language filter
  - Max duration filter

**Highlights:**

- “Why this was recommended” expander powered by GPT-4o-mini.
- Mock OTT dataset (`data.csv`) with genres, languages, tags, descriptions.
- Shows understanding of embeddings, retrieval, and explainability.

**Use case:** Prototype for smarter OTT content discovery.

---

## 🔹 Project 3 – Whisper Subtitle Generator (Transcript + SRT)

**Folder:** `whisper-subtitles`

A simple Whisper-based subtitle helper:

- Upload an audio file (MP3 / WAV / M4A).
- Get a transcript using `whisper-1`.
- Download:
  - Transcript as `.txt`
  - Naive SRT subtitles as `.srt` (sentence-based, fixed window timing).

**Highlights:**

- Multimodal AI pipeline: audio → text → structured output.
- Encapsulated logic in `transcribe.py` + Streamlit UI in `app.py`.
- Shows understanding of ASR and basic subtitle structuring.

**Use case:** Early prototype for internal FAST/OTT subtitle tooling.

---

## 🧩 Tech Stack

- Python, Streamlit
- OpenAI APIs (GPT-4o-mini, embeddings, Whisper)
- Pandas, NumPy, dotenv, git

---

## 🚀 Next

I’m actively expanding this repo with:

- More AI tools (RAG, TTS/dubbing, churn + LTV models).
- Deeper case-study style documentation and product write-ups.

If you’d like to discuss these projects or roles in AI Product / Applied AI, feel free to reach out using the details below:
- Email: *kshitijbhingare@gmail.com*
- LinkedIn: *https://www.linkedin.com/in/kshitijbhingare/*
