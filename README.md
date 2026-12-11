# ScentMind: a multi-agent perfume recommender

A small Flask web app where three agents work together to recommend perfumes. You pick at least three scents you like (rose, jasmine, vanilla, sea…), and the app works out your scent profile, finds matching perfumes in a dataset of real fragrances and describes them.

The interface is in Armenian.

## How the agents work together

```mermaid
flowchart LR
    U[User picks 3+ scents] --> O[Orchestrator]
    O --> E[Expert agent<br/>rule-based]
    E -- scent profile --> M[ML agent<br/>k-nearest neighbours]
    M -- top 5 perfumes --> L[LLM agent<br/>Ollama or templates]
    L -- descriptions + summary --> R[Result page]
```

| Agent | File | What it does |
|---|---|---|
| Expert agent | `agents/expert_agent.py` | A rule-based expert system. A knowledge base of six scent families (floral, woody, fresh, oriental, gourmand, fougère) maps the chosen scents to a primary family, keywords, and a suggested occasion and season. |
| ML agent | `agents/ml_agent.py` | Turns every perfume's notes into a multi-hot vector (`MultiLabelBinarizer`) and finds the nearest perfumes to the profile's keywords with cosine k-nearest neighbours. The model is trained on first run and cached in `models/`. |
| LLM agent | `agents/llm_agent.py` | Writes a two-sentence description of each perfume and a short summary with a local LLM through [Ollama](https://ollama.com) (`llama3.2`). If Ollama is not running, it falls back to template descriptions, so the app works without it. |
| Orchestrator | `orchestrator.py` | Runs the three agents in order and collects their output for the result page. |

## Data

The ML agent uses the [Perfume Recommendation Dataset](https://www.kaggle.com/datasets/nandini1999/perfume-recommendation-dataset) from Kaggle (CC0): 2,191 perfumes with `Name`, `Brand`, `Description`, `Notes` and `Image URL` columns. It is not included in this repository: download `final_perfume_data.csv` and save it as `data/perfumes.csv`. The loader looks for the notes, name and brand columns by common names, so similar perfume datasets also work.

## Run

```bash
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000. For LLM-written descriptions, install Ollama and run `ollama pull llama3.2` first; otherwise the template descriptions are used.

Set `FLASK_SECRET_KEY` in the environment to keep sessions across restarts; otherwise a random key is generated at start-up.

## Files

| Path | What it is |
|---|---|
| `app.py` | Flask routes: home page, quiz, `/analyze`, result page |
| `orchestrator.py` | Runs the agent pipeline |
| `agents/` | Expert, ML and LLM agents |
| `templates/`, `static/` | HTML pages and styles |
