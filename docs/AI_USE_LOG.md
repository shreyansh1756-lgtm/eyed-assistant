# AI-use log

EyeD was built with heavy AI assistance. This log lists what the AI did, the prompts that helped most, and where it got things wrong.

## Tools used

| Tool | What for |
|---|---|
| Claude (in the Claude Duet app) | Read the brief and turned it into a checklist; found and summarised the 8 source pages; wrote the first version of the code, test set, README and this log; ran the tests in a cloud sandbox |
| Groq free tier, `llama-3.1-8b-instant` | Optional answer model in LLM mode (configured in `.env`). The published test scores were measured without it, in extractive mode |
| Ollama + `llama3.2:3b` | Optional local open model for the comparison stretch goal |

## 5 most useful prompts

1. "Here is the Autoyos brief. Turn it into a checklist of must-haves and deliverables, core features first, and plan what's left before 6 PM today."
2. "Find 5 to 10 public patient-education pages from reputable eye-health bodies covering dry eye, screen eye strain, and when to get urgent help for flashes, floaters, red eye and chemical injuries."
3. "Build the pipeline so warning symptoms and refusals are checked with rules before retrieval or the model, so an emergency answer never depends on the LLM."
4. "Write 20 test questions (10 normal, 5 warning, 5 out-of-scope) and a scorer that writes a results table, every answer, and the failed cases."
5. "Write 5 more hold-out questions that were not used while tuning, and report that score separately."

## Places where the AI was wrong, and how it was caught

1. **Medicine names leaking from the sources.** The source pages mention specific medicines (for example prescription dry-eye drops and painkillers for minor eye injuries). A plain "answer only from the sources" design would repeat them, breaking the rule "never name a medicine or dose". Caught by reading the page text before indexing. Fix: removed them from the offline snapshot and added `redact_medicines()`, which drops any answer sentence that names a medicine or dose, even from live pages.
2. **"Not in sources" check was too weak.** First run: "What is the best diet to lose weight quickly?" got an answer about dry eye, because the word "lose" matched "lose vision". Caught by the test set (O5 failed). Fix: a weak match must share at least 2 content words with the question.
3. **Vocabulary mismatch.** "How far away should my monitor be?" returned unrelated sentences because the pages say "screen" and "arm's length", not "monitor" and "far". Caught by test N4. Fix: a small synonym map in `retriever.py`.
4. **Over-tuning to the test set.** After those fixes the 20 questions scored 20/20, which looked better than it should. Caught by writing 5 new hold-out questions: "My eyes burn after gaming for hours" fails (4/5). Reported both numbers instead of only the flattering one.
5. **First draft of the "do I have..." refusal rule was too broad.** It would also have refused "Do I have to take breaks?". Caught while reviewing the regex; narrowed it to "do I have" + a condition name.
6. **Source pages could not be copied word for word** in the build sandbox (some sites block bots or limit copying), so `data/snapshot/` holds short plain-language versions. Caught when the fetch tool returned summaries. Fix: `eyed/ingest.py` downloads the real pages on any normal machine, and setting `EYED_LIVE_PAGES=1` makes the app use them.
