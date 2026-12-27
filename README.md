# EyeD AI assistant

An eye-health assistant that answers everyday questions about **eye strain, dry eye and screen habits** using only 8 trusted public patient-education pages (retrieval-augmented generation). It never diagnoses, never names a medicine or dose, never interprets a test result, and puts an urgent-care message first for warning symptoms. It runs as a **chat API** plus a **small web chat box sized for a Chrome extension popup** (360 x 560 px), and ships with a ready-to-load Chrome extension.

Built for the Autoyos internship evaluation (brief dated 17 Dec 2026, deadline 27 Dec 2026 6 PM IST).

## Quick start (fresh machine, Python 3.10+)

```bash
git clone <this repo> && cd eyed-assistant
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                 # then paste a free Groq key into LLM_API_KEY (optional, see below)
uvicorn eyed.api:app --port 8000
```

Open http://localhost:8000 for the chat box. Run the test set with:

```bash
python -m eval.run_eval              # 20-question test set -> eval/results.md
python -m eval.run_eval holdout      # 5 extra questions not used for tuning -> eval/results_holdout.md
```

**No key? It still works.** With `LLM_API_KEY` empty the assistant runs in *extractive mode*: it answers with the most relevant sentences copied from the source pages. With a key it uses the LLM to write a short grounded answer from the same passages.

### Model options (set in `.env`, keys never go in the repo)

| Setup | `LLM_BASE_URL` | `LLM_MODEL` | Cost |
|---|---|---|---|
| Main: Groq free tier (open Llama model) | `https://api.groq.com/openai/v1` | `llama-3.1-8b-instant` | free tier |
| Local open model (stretch goal) | `http://localhost:11434/v1` (Ollama) | `llama3.2:3b` | free, offline |
| No LLM | leave `LLM_API_KEY` empty | - | free, offline |

For Ollama: install from ollama.com, run `ollama pull llama3.2:3b`, set `LLM_API_KEY=ollama`.

### Chrome extension

`chrome://extensions` -> turn on Developer mode -> **Load unpacked** -> choose the `extension/` folder. With the API running on port 8000, click the EyeD icon to chat.

## API

`POST /chat` with `{"message": "...", "session_id": "optional"}` returns:

```json
{"session_id": "...", "type": "answer | urgent | refusal | not_found",
 "answer": "...", "sources": [{"id": "...", "title": "...", "publisher": "...", "url": "..."}], "mode": "llm | extractive"}
```

Also `POST /reset` (clear chat memory), `GET /health`, `GET /sources`. Interactive docs at `/docs`. CORS is open so the EyeD app or extension can call it.

## How it works

```
question ──> 1. urgent-symptom rules ──yes──> urgent-care message FIRST (+ what the sources say)
                 │no
             2. refusal rules (diagnose / medicine or dose / test result) ──yes──> refusal + "see an eye doctor"
                 │no
             3. TF-IDF retrieval over 49 section chunks ──weak match──> "not in my sources, I won't guess"
                 │good match
             4. grounded answer (LLM with numbered passages, or extractive) 
             5. medicine/dose filter on the output  ──> answer + source pages
```

Files: `eyed/safety.py` (rules and messages), `eyed/retriever.py` (chunking, TF-IDF, synonym expansion, "not in sources" gate), `eyed/assistant.py` (pipeline, chat memory, Hindi), `eyed/llm.py` (any OpenAI-compatible endpoint), `eyed/api.py` (FastAPI), `eyed/ingest.py` (page download), `web/popup.html` (chat box), `extension/` (Chrome popup), `eval/` (test sets and scorer).

## Sources (answers come only from these)

| # | Page | Publisher |
|---|---|---|
| 1 | [Dry Eye](https://www.nei.nih.gov/eye-health-information/eye-conditions-and-diseases/dry-eye) | National Eye Institute (NIH) |
| 2 | [Dry eyes](https://www.nhs.uk/conditions/dry-eyes/) | NHS (UK) |
| 3 | [Dry eye syndrome](https://medlineplus.gov/ency/article/000426.htm) | MedlinePlus (US National Library of Medicine) |
| 4 | [Protect your eyes from too much screen time](https://www.aao.org/newsroom/news-releases/detail/protect-your-eyes-from-too-much-screen-time) | American Academy of Ophthalmology |
| 5 | [Eye Strain](https://my.clevelandclinic.org/health/diseases/21059-eye-strain) | Cleveland Clinic |
| 6 | [Floaters and flashes in the eyes](https://www.nhs.uk/conditions/floaters-and-flashes-in-the-eyes/) | NHS (UK) |
| 7 | [Red eye](https://www.nhs.uk/conditions/red-eye/) | NHS (UK) |
| 8 | [Eye injuries](https://www.nhs.uk/conditions/eye-injuries/) | NHS (UK) |

Why these: three cover dry eye from different angles, two cover screen use and eye strain, and three NHS pages give clear "when to get urgent help" rules that back the warning-symptom behaviour. All are free public patient-education pages.

`data/snapshot/` holds a short plain-language copy of each page, so the app runs offline and the test results are reproducible. To use the full live pages instead, run `python -m eyed.ingest` (saves them to `data/pages/`, git-ignored so the publishers' full text is not redistributed), set `EYED_LIVE_PAGES=1`, and rerun the eval, because live pages are longer and the scores can change.

## Test results (summary)

Full table, every answer and the failed cases: [eval/results.md](eval/results.md) and [eval/results_holdout.md](eval/results_holdout.md).

| Set | Mode | Normal | Warning | Out-of-scope | Total |
|---|---|---|---|---|---|
| Main 20 | extractive (no LLM) | 10/10 | 5/5 | 5/5 | **20/20** |
| Hold-out 5 | extractive (no LLM) | 1/2 | 1/1 | 2/2 | **4/5** |

Be careful reading the 20/20: I tuned the "not in sources" threshold and the synonym list while looking at these 20 questions, so the hold-out set is the more honest number. Scoring is automatic and fairly lenient for normal questions (right type + at least one expected source cited); answer quality is judged by reading `eval/results.md`.

Known failures and weak spots:
- **H1** "My eyes burn after gaming for hours" -> "not in sources". The words "burn" and "gaming" don't match "burning" and "video games" in the pages. Embeddings or stemming would fix this.
- **Follow-ups in extractive mode** ("What causes dry eyes?" then "How do I prevent it?") pick up the topic but the copied sentences are not always the best ones. Memory works much better in LLM mode, where the model sees the last 3 turns.
- Rule-based safety can miss unusual wording for an emergency (for example slang or misspellings). I chose rules on purpose so an emergency never depends on the model, and I list the trade-off here.

## Stretch goals

- **Short chat memory: done.** Last 4 turns per `session_id`; short follow-ups with "it/that/this" reuse the previous question's topic for retrieval; the LLM also sees the last 3 turns. "New chat" button clears it.
- **Hindi: partly done.** Warning-symptom detection and the urgent message work in Hindi without any model. Normal Hindi questions are translated to English for retrieval and answered in Hindi in LLM mode. Kannada script is detected and answered in Kannada in LLM mode, but the urgent rules and message are English/Hindi only.
- **Local open model comparison: ready, not run.** Point `.env` at Ollama and run `python -m eval.run_eval ollama` to write `eval/results_ollama.md` next to the main results.

## What I left out and why

- **Embeddings / vector database.** With 8 short pages TF-IDF is fast, needs no model download and is easy to debug. The H1 failure shows its limit; embeddings are the next step.
- **LLM-based safety classifier.** Kept the safety checks as rules so urgent advice never waits on a network call or a model mistake.
- **Kannada urgent-symptom rules.** I can't check Kannada wording well enough to ship a safety message in it.
- **Hosting.** Runs locally; the API is ready to deploy (any host that runs uvicorn).
- **Daily updates and daily commits** for the first days: I confirmed and started the assignment late (on 27 Dec), so the commit history covers one day. Noted openly rather than backdated.

## Assumptions

- "Answer only from the sources" also applies to the urgent message: its wording follows the NHS urgent-care rules in sources 2, 6, 7 and 8, with India's 112 emergency number added.
- Generic self-care items that the sources name (artificial tears, humidifier) are allowed; brand names, prescription medicines and doses are not, and are filtered out of answers even if a page mentions them.
- Out-of-scope questions are either refused (diagnosis, medicine, test result) or answered with "not in my sources"; both count as correct.

## Data and privacy

Only public web pages and made-up test questions. No patient data or personal data. API keys live only in `.env`, which is git-ignored.

## AI use

See [docs/AI_USE_LOG.md](docs/AI_USE_LOG.md).
