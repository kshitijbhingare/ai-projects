import os
from dotenv import load_dotenv
from openai import OpenAI
import streamlit as st

# Load env vars from .env in parent folder
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("OPENAI_API_KEY not found in .env")

client = OpenAI(api_key=api_key)

st.set_page_config(page_title="AI PM Agent", page_icon="🧠")

st.title("🧠 AI Product Manager Agent (v0.1)")
st.write("Describe a product idea, and I’ll generate useful PM artefacts for you.")

product_idea = st.text_area(
    "Product idea / problem statement",
    height=180,
    placeholder=(
        "Example: A mobile app that helps users track what they watch across multiple OTT platforms "
        "and recommends personalized content based on cross-platform viewing history."
    ),
)

mode = st.selectbox(
    "What do you want me to generate?",
    [
        "PRD outline",
        "User stories",
        "Risks & assumptions",
        "RICE analysis",
    ],
)

if st.button("Generate"):
    if not product_idea.strip():
        st.error("Please enter a product idea first.")
    else:
        with st.spinner("Thinking like a Principal Product Manager..."):
            system_prompt = """You are a Principal Product Manager at a top tech company.
You write sharp, structured, concise product artefacts.
You always respond in GitHub-flavored Markdown using clear headings (##, ###) and bullet points.
You do not add introductions or summaries unless asked."""

            user_prompt = f"""
Product idea / problem statement:
{product_idea}

Requested output type: {mode}

Instructions:
- If PRD outline:
  - Use headings: ## Problem, ## Target Users, ## Use Cases, ## Success Metrics, ## Constraints, ## Open Questions.
  - Under each heading, use bullet points.
- If User stories:
  - Group by feature/area with headings (## Onboarding, ## Discovery, etc.).
  - Under each heading, list stories in the format:
    - As a <type of user>, I want <capability>, so that <value>.
- If Risks & assumptions:
  - Use headings: ## Product Risks, ## Technical Risks, ## GTM Risks, ## Key Assumptions.
  - 3–5 bullets under each.
- If RICE analysis:
  - Create a Markdown table with columns: Feature, Reach, Impact, Confidence, Effort, RICE.
  - Include 3–5 rows, with rough but realistic numbers.

Be specific, avoid generic buzzwords, and keep it practical.
"""

            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )

            output = response.choices[0].message.content
            st.caption(f"Mode: {mode}")
            st.markdown("### Output")
            st.markdown(output)
            st.download_button(
               label="💾 Download as Markdown",
               data=output,
               file_name=f"{mode.replace(' ', '_').lower()}_output.md",
               mime="text/markdown"
               )

