# AI-First CRM HCP Module - Log Interaction Screen

This project implements the Round 1 technical assignment: an AI-first CRM screen for field representatives to log Healthcare Professional interactions using either a structured form or a conversational AI interface.

## Tech Stack

- Frontend: React, Redux Toolkit, Vite, Inter font
- Backend: Python, FastAPI
- Agent framework: LangGraph
- LLM: Groq `gemma2-9b-it` by default, with optional `llama-3.3-70b-versatile`
- Database: SQLAlchemy with SQLite for local demo; compatible with Postgres or MySQL through `DATABASE_URL`

## What the App Does

- Select an HCP and view territory, specialty, institution, and AI relationship context.
- Log interactions through a structured CRM form.
- Log interactions through chat using a LangGraph agent.
- Demo all required sales tools from the UI.
- Persist interactions to the database.
- Use Groq LLM summarization and intent routing when `GROQ_API_KEY` is configured.

## LangGraph Agent Role

The LangGraph agent acts as the orchestration layer between field-rep language and CRM actions. It classifies the user message, routes the request to the correct tool node, optionally uses the Groq `gemma2-9b-it` model for intent classification and interaction summarization, then returns structured CRM data to the frontend.

The graph is defined in `backend/app/agents/hcp_agent.py`.

## Agent Tools

1. **Log Interaction**
   - Captures HCP ID, channel, date, product, objective, notes, samples, sentiment, summary, next step, and compliance flags.
   - Uses the LLM for CRM-ready summarization when a Groq API key is present.

2. **Edit Interaction**
   - Updates an existing interaction record.
   - Re-runs sentiment and compliance flag detection when notes change.

3. **Get HCP Profile**
   - Retrieves specialty, institution, territory, prescribing interest, and relationship notes for the selected HCP.

4. **Suggest Next Best Action**
   - Uses recent interaction sentiment and HCP context to recommend a sales follow-up.

5. **Search Medical Content**
   - Finds relevant content from a small internal content library for clinical objections, guidelines, safety, and access needs.

6. **Schedule Follow-Up**
   - Creates a draft follow-up action with reason and timing.

## Backend Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` and add a Groq token:

```env
GROQ_API_KEY=your-groq-api-key
GROQ_MODEL=gemma2-9b-it
DATABASE_URL=sqlite:///./hcp_crm.db
```

Run FastAPI:

```bash
uvicorn app.main:app --reload --port 8000
```

Open API docs:

```text
http://127.0.0.1:8000/docs
```

## Postgres or MySQL

For Postgres:

```env
DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/hcp_crm
```

For MySQL:

```env
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/hcp_crm
```

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open:

```text
http://127.0.0.1:5173
```

## Demo Prompts for Video

Use the buttons in the **LangGraph Tool Demo** panel, or paste these prompts into the chat:

```text
Log visit product: CardioMet XR. HCP was interested and requested guideline data plus samples.
Edit interaction 1. Add that the HCP raised an access concern and requested patient affordability material.
Show HCP profile and key relationship context.
Recommend next best action for this HCP.
Find guideline and safety content for endocrinology objections.
Schedule follow up to share safety evidence and affordability material.
```

## Suggested 10-15 Minute Recording Flow

1. Briefly summarize the assignment: AI-first HCP CRM log interaction screen for life-science field representatives.
2. Show the React screen: HCP selector, profile context, structured form, chat interface, and tool demo area.
3. Submit one structured interaction.
4. Use chat to log an interaction and show the AI summary/sentiment.
5. Run the six tool buttons and show that each returns structured output.
6. Show FastAPI docs and explain the `/api/interactions` and `/api/agent` routes.
7. Show `hcp_agent.py` and explain the LangGraph nodes and conditional routing.
8. Show `hcp_tools.py` and explain how tools map to sales workflows.
9. Mention that Groq `gemma2-9b-it` is configured through `.env`.
10. Explain that SQLAlchemy supports SQLite locally and Postgres/MySQL for production.

## Submission

Upload this repository to GitHub, then submit the GitHub repository link and the video recording link in the Google Form:

```text
https://forms.gle/XdvLNBJkbdVDGADM8
```
"# FullStack-Assingment" 
