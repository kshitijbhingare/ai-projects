# AI Product Manager Agent – PRD (v0.1)

## 1. Overview

The AI Product Manager Agent is a small internal tool that helps Product Managers generate first-draft PM artefacts (PRDs, user stories, risk lists, RICE analysis) from a rough product idea or problem statement. 

Instead of starting from a blank page, PMs can paste context and get a structured, opinionated first draft which they then review and edit. v0.1 is a personal/internal tool used by me to speed up product thinking and interview preparation.


## 2. Problem

PMs and founders often:

- Spend too much time staring at a blank page when writing PRDs or user stories.
- Repeat the same mental frameworks (problem, users, risks, metrics) for every new idea.
- Delay documentation because it feels heavy and tedious.
- Struggle to quickly explore multiple directions for a feature in early stages.

This leads to:

- Slower iteration and decision-making.
- Inconsistent quality of product artefacts.
- Wasted time on formatting and structure instead of actual thinking.


## 3. Target Users

**Primary:**
- Product Managers (mid–senior) working on digital products.
- PMs preparing for product interviews who need to generate practice PRDs and cases quickly.

**Secondary:**
- APMs and founders without dedicated PM support.
- Solo builders who want structured thinking around their ideas.

**For v0.1 specifically:**
- Me (Kshitij) using it as a personal productivity and learning tool.



## 4. Goals & Non-Goals

**Goals (v0.1):**
- Help generate a clear first draft of:
  - PRD outlines
  - User stories
  - Risks & assumptions
  - RICE analysis
- Reduce time to go from idea → structured document.
- Encode good PM structure and thinking into prompts.

**Non-Goals (v0.1):**
- Replace PM judgement or final editing.
- Integrate directly with tools like JIRA, Notion, Confluence.
- Handle company-specific workflows or approval flows.
- Guarantee correctness of every detail (it is a draft assistant, not a source of truth).



## 5. Use Cases

1. **Idea → PRD outline**
   - PM has a rough idea and wants a structured PRD draft in <5 minutes.

2. **Idea → User stories**
   - PM wants a set of grouped user stories to use as a starting point for backlog grooming.

3. **Idea → Risk scan**
   - PM wants a quick view of product/tech/GTM risks and assumptions to use in a review meeting.

4. **Feature options → RICE analysis**
   - PM wants to quickly compare 3–5 feature ideas with rough RICE scores to guide prioritisation discussion.

5. **Interview prep**
   - Candidate wants to practice turning random prompts into PRDs + stories + risks quickly.



## 6. User Stories

- As a PM, I want to paste a rough product idea and get a PRD outline, so that I don’t have to start from a blank page.
- As a PM, I want to generate grouped user stories from the same idea, so that I can quickly move into backlog discussion.
- As a PM, I want a risk & assumptions list, so that I don’t miss obvious failure modes during reviews.
- As a PM, I want a RICE table for several feature options, so that I can communicate prioritisation more clearly.
- As a PM, I want to download the generated artefact as a markdown file, so that I can store or edit it in my own tools.


## 7. Solution Overview

v0.1 is a simple web app built with Streamlit and the OpenAI API:

- A single-page interface:
  - Text area for "Product idea / problem statement".
  - Dropdown to choose artefact type (PRD outline, User stories, Risks & assumptions, RICE analysis).
  - "Generate" button.
- When the user clicks Generate:
  - The app sends a structured prompt (system + user) to an LLM (gpt-4o-mini).
  - The model returns markdown-formatted content following predefined structures.
  - The app renders the markdown and offers a "Download as Markdown" option.
- No data is stored in a database in v0.1; everything is in-memory and ephemeral.



## 8. Functional Requirements (v0.1)

1. **Input**
   - Text area to capture product idea (at least 20–30 words).
   - Dropdown to select artefact type (PRD outline, User stories, Risks & assumptions, RICE analysis).

2. **Processing**
   - Construct and send a structured prompt to the LLM with:
     - System message encoding PM role and style.
     - User message containing idea + requested mode + formatting instructions.
   - Handle error states (e.g., missing input, API failure) with basic messages.

3. **Output**
   - Display markdown output with headings and bullet points.
   - Show selected mode as a caption.
   - Provide a "Download as Markdown" button that saves the output as a `.md` file.

4. **Configuration**
   - API key loaded securely from `.env` file.
   - Model selectable in code (default: gpt-4o-mini).



## 9. Non-Functional Requirements

- **Performance:** 
  - Response time under ~5 seconds for typical prompts.
- **Reliability:** 
  - Graceful error message if the LLM call fails or times out.
- **Usability:** 
  - Simple, single-screen UI that works on desktop browser.
- **Security:**
  - API key never hardcoded in code; always loaded from environment.
  - No persistence of user input in v0.1.
- **Cost:**
  - Per-run cost should remain low by using small models and concise prompts.



## 10. Success Metrics

For personal use:

- I actively use the tool for my own PRDs, stories, and interview prep.
- I am able to go from idea → structured draft document in < 5 minutes.
- I generate and keep at least 10+ artefacts that I would be comfortable showing in interviews or portfolio.

For a hypothetical team deployment:

- ≥ 70% of PRDs or feature writeups start from an AI-generated draft.
- Self-reported reduction in "blank page" time for PMs by at least 30%.
- PM satisfaction score for the tool ≥ 4/5 after initial rollout.



## 11. Risks & Assumptions

**Risks:**
- Generated content may be too generic or miss critical edge cases.
- Junior PMs might over-trust the output without critical thinking.
- Overuse of templates could lead to formulaic documents that stakeholders ignore.
- API changes, cost changes, or outages could affect reliability.

**Assumptions:**
- PMs are comfortable editing drafts instead of writing from scratch.
- Company policies allow non-sensitive ideas to be sent to an external LLM.
- The underlying model remains good enough at structured markdown output.



## 12. Future Scope (v1+)

- Support additional artefacts:
  - Problem framing docs, PRFAQs, experiment design documents.
- Integration with tools:
  - Export directly to Confluence, Notion, JIRA, Linear.
- Personalisation:
  - Save company- or team-specific templates and prompts.
- History:
  - Store generated artefacts per user for future retrieval and comparison.
- Collaboration:
  - Share links to generated drafts with teammates for comments.

