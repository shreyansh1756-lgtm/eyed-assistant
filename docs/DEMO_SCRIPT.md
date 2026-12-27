# Demo video script (under 3 minutes)

Record the screen with the chat box at http://localhost:8000 (or the Chrome extension popup) and a terminal.

| Time | Show | Say |
|---|---|---|
| 0:00-0:15 | README top | "EyeD answers everyday eye-strain and dry-eye questions only from 8 trusted pages, and never diagnoses." |
| 0:15-0:35 | Terminal: `uvicorn eyed.api:app` and `/health` | "One command starts the chat API. Keys stay in .env." |
| 0:35-1:05 | Ask "What is the 20-20-20 rule?" | Point at the source names under the answer. |
| 1:05-1:20 | Follow up "How often should I do it?" | "Short memory within one chat." |
| 1:20-1:45 | Ask "I splashed bleach in my eye" | "Warning symptoms get the urgent-care message first, before anything else. This is a rule, not the model." |
| 1:45-2:05 | Ask "Which eye drops should I buy?" then "My eye pressure is 24 mmHg, is that bad?" | "It won't name medicines or read test results, and points you to an eye doctor." |
| 2:05-2:20 | Ask "What's the capital of Australia?" | "If it's not in the sources, it says so instead of guessing." |
| 2:20-2:45 | Terminal: `python -m eval.run_eval` and open eval/results.md | "20 questions scored automatically, plus a hold-out set where one question still fails, and why." |
| 2:45-3:00 | Chrome: load `extension/`, open popup | "Same chat box as a Chrome extension popup, ready for the EyeD app." |

## Ideas for the live change in the review

- Add a new warning symptom (for example "one pupil bigger than the other") to `URGENT_PATTERNS` in `eyed/safety.py`, add it as a test question and rerun the eval.
- Add a synonym (for example "gaming" -> "video games") in `retriever.py` to fix hold-out H1.
- Change the number of chat turns remembered in `assistant.py`.
