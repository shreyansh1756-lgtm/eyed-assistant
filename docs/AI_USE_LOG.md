# AI-use log

EyeD was built with heavy AI assistance. This log lists what the AI did, the prompts that helped most, and where it got things wrong.

## Tools used

| Tool | What for |
|---|---|
| Claude (in the Claude Duet app) | Read the brief and turned it into a checklist; found and summarised the 8 source pages; wrote the first version of the code, test set, README and this log; ran the tests in a cloud sandbox |
| Claude (second session, 31 Dec 2026 to 1 Jan 2027) | Found why hold-out question H1 failed; wrote the retrieval, safety and source-credit changes, the new test sets and the README results; ran the tests without a model key |
| Groq free tier, `openai/gpt-oss-20b` | Writes answers in LLM mode and runs the emergency check (configured in `.env`). Replaced `llama-3.1-8b-instant`, which Groq has shut down. Only the "rules + LLM check" score was measured with it; the other published scores are without a model |
| Ollama + `llama3.2:3b` | Optional local open model for the comparison stretch goal |

## 5 most useful prompts

1. "Here is the Autoyos brief. Turn it into a checklist of must-haves and deliverables, core features first, and plan what's left before 6 PM today."
2. "Find 5 to 10 public patient-education pages from reputable eye-health bodies covering dry eye, screen eye strain, and when to get urgent help for flashes, floaters, red eye and chemical injuries."
3. "Build the pipeline so warning symptoms and refusals are checked with rules before retrieval or the model, so an emergency answer never depends on the LLM."
4. "Write 20 test questions (10 normal, 5 warning, 5 out-of-scope) and a scorer that writes a results table, every answer, and the failed cases."
5. "Write 5 more hold-out questions that were not used while tuning, and report that score separately."

## Second session: 31 Dec 2026 to 1 Jan 2027

I started by asking Claude to run both test sets without changing any code and show which question failed. The changes that followed:

| Change | Result |
|---|---|
| More synonyms, spaCy word vectors and an eye/screen topic check | 3/13 to 10/13 on unseen questions |
| Broader urgent-symptom rules | 36/36 on the questions used to write them, but only 2/12 and 3/12 emergencies caught on new ones |
| "Get medical help now if..." line on every non-urgent reply | Does not depend on wording or on the model |
| LLM emergency check after the rules | 12/12 emergencies caught and 8/8 with no false alarm on 20 fresh questions |
| Source credits worked out from the answer's text | 6/6 on the new source check |

**What I did:** chose which fixes to go ahead with, asked for the LLM check, ran the tests that need a model key on my own laptop, and tried the app in the browser.

**What Claude did:** wrote the code, the test questions and the documentation. The test questions are made up by an AI, not taken from real users.

## Places where the AI was wrong, and how it was caught

1. **Medicine names leaking from the sources.** The source pages mention specific medicines (for example prescription dry-eye drops and painkillers for minor eye injuries). A plain "answer only from the sources" design would repeat them, breaking the rule "never name a medicine or dose". Caught by reading the page text before indexing. Fix: removed them from the offline snapshot and added `redact_medicines()`, which drops any answer sentence that names a medicine or dose, even from live pages.
2. **"Not in sources" check was too weak.** First run: "What is the best diet to lose weight quickly?" got an answer about dry eye, because the word "lose" matched "lose vision". Caught by the test set (O5 failed). Fix: a weak match must share at least 2 content words with the question.
3. **Vocabulary mismatch.** "How far away should my monitor be?" returned unrelated sentences because the pages say "screen" and "arm's length", not "monitor" and "far". Caught by test N4. Fix: a small synonym map in `retriever.py`.
4. **Over-tuning to the test set.** After those fixes the 20 questions scored 20/20, which looked better than it should. Caught by writing 5 new hold-out questions: "My eyes burn after gaming for hours" fails (4/5). Reported both numbers instead of only the flattering one.
5. **First draft of the "do I have..." refusal rule was too broad.** It would also have refused "Do I have to take breaks?". Caught while reviewing the regex; narrowed it to "do I have" + a condition name.
6. **Source pages could not be copied word for word** in the build sandbox (some sites block bots or limit copying), so `data/snapshot/` holds short plain-language versions. Caught when the fetch tool returned summaries. Fix: `eyed/ingest.py` downloads the real pages on any normal machine, and setting `EYED_LIVE_PAGES=1` makes the app use them.
7. **Urgent rules that only worked on their own examples.** The broadened rules scored 36/36 on the questions used to write them, then caught 2 of 12 emergencies on new ones. Caught by writing a new set after the rules were frozen. Fix: the LLM check, which can add an urgent warning but never cancel one.
8. **A default model that no longer existed.** The app still pointed to `llama-3.1-8b-instant`, so every model call failed and the first LLM-mode score meant nothing. Caught when I ran the test with a real key and it warned about failed calls. Fix: moved to `openai/gpt-oss-20b`, and the test now prints the actual error.
9. **An LLM score that was not a fair test.** The first working run caught 12/12, but Claude had written the model's instructions after seeing those questions, and some calls hit the rate limit. Fix: 20 fresh questions, run once with the instructions frozen and no failed calls.
10. **Missing source credit.** An answer used advice from two pages but listed only the Cleveland Clinic. Caught in a screenshot of the running app. Fix: the app compares the answer with the passages and credits each page it clearly used, with a check in `eval/test_sources.py`.
