"""EyeD assistant pipeline: safety rules (+ LLM check) -> retrieval -> grounded answer -> medicine filter -> safety line."""
import re
from collections import defaultdict

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

from . import safety
from .llm import LLM
from .retriever import MIN_SCORE, Retriever

SYSTEM_PROMPT = """You are EyeD, an eye-health information assistant for everyday questions about eye strain, dry eye and screen habits.
Rules you must follow:
1. Use ONLY the numbered source passages given to you. Do not use outside knowledge.
2. Cite the passages you used with their numbers in square brackets, like [1] or [2][3].
3. If the passages do not contain the answer, reply with exactly: NOT_IN_SOURCES
4. Never diagnose, never name a medicine, eye drop brand or dose, and never interpret a test result. If asked, say you can't and suggest seeing an eye doctor.
5. Keep answers short (2-5 sentences), plain and friendly. Do not add a list of sources at the end; the app adds it.
{lang_rule}"""

LANG_RULE = {
    "en": "",
    "hi": "6. The user wrote in Hindi. Write your whole answer in simple Hindi (Devanagari).",
    "kn": "6. The user wrote in Kannada. Write your whole answer in simple Kannada.",
}
FOLLOW_UP_HINTS = re.compile(r"(\b(it|that|this|they|them|those|these)\b|^(and|what about|how about|how often|how long)\b)", re.I)

CITATION = re.compile(r"\s*[\[【]\s*\d+(\s*[,;]\s*\d+)*[^\]】]{0,20}[\]】]")  # [1], [1, 3], 【2】
MIN_SHARED = 3  # words a passage must share with a sentence to be credited as its source
COMMON = set(ENGLISH_STOP_WORDS) | {"eye", "eyes", "help", "try", "like", "use", "using"}


def _content_words(text):
    words = re.findall(r"[a-z]+|\d+", text.lower())
    return {re.sub(r"(ing|ed|es|s)$", "", w) if len(w) > 4 else w for w in words if w not in COMMON and (len(w) > 2 or w.isdigit())}


class EyeDAssistant:
    def __init__(self, llm: LLM | None = None):
        self.retriever = Retriever()
        self.llm = llm or LLM()
        self.history = defaultdict(list)  # session_id -> [(user, assistant)]

    # ---------- helpers ----------
    def _sources_for(self, chunks):
        seen, out = set(), []
        for c in chunks:
            if c.source_id not in seen:
                seen.add(c.source_id)
                s = self.retriever.sources[c.source_id]
                out.append({"id": s["id"], "title": s["title"], "publisher": s["publisher"], "url": s["url"]})
        return out

    def _retrieval_query(self, message, session_id):
        hist = self.history.get(session_id) or []
        if hist and len(message.split()) <= 8 and FOLLOW_UP_HINTS.search(message):
            return f"{message} {message} {hist[-1][0]}"  # current question weighted 2x, previous one adds the topic
        return message

    def _extractive(self, query, hits, semantic=False):
        """No-LLM fallback: the most relevant sentences from the best passages, verbatim."""
        cands = []
        top = hits[0][1]
        for chunk, score in [h for h in hits[:3] if h[1] >= 0.6 * top]:
            sents = [s for s in re.split(r"(?<=[.!?])\s+", chunk.text) if len(s.split()) >= 4]
            if sents:
                sims = self.retriever.sentence_scores(query, sents, semantic)
                cands += [(float(sim) + 0.3 * score, sent, chunk) for sim, sent in zip(sims, sents)]
        cands.sort(key=lambda x: -x[0])
        picked, seen = [], []
        for c in cands:
            words = set(re.findall(r"\w+", c[1].lower()))
            if c[0] <= 0.05 or any(len(words & w) / max(1, len(words | w)) > 0.5 for w in seen):
                continue  # skip weak or near-duplicate sentences (two pages often say the same thing)
            picked.append(c); seen.append(words)
            if len(picked) == 3:
                break
        if not picked:
            return None, []
        text = " ".join(p[1] for p in picked)
        return text, [p[2] for p in picked]

    def _generate(self, message, lang, hits, session_id):
        context = "\n\n".join(f"[{i+1}] ({c.heading}) {c.text}" for i, (c, _) in enumerate(hits))
        msgs = [{"role": "system", "content": SYSTEM_PROMPT.format(lang_rule=LANG_RULE.get(lang, ""))}]
        for u, a in (self.history.get(session_id) or [])[-3:]:
            msgs += [{"role": "user", "content": u}, {"role": "assistant", "content": a}]
        msgs.append({"role": "user", "content": f"Source passages:\n{context}\n\nQuestion: {message}"})
        out = self.llm.chat(msgs)
        if "NOT_IN_SOURCES" in out:
            return None, []
        marked = {int(n) - 1 for m in CITATION.finditer(out) for n in re.findall(r"\d+", m.group(0).split("†")[0])}
        out = CITATION.sub("", out).strip()
        # The model's own marks are unreliable, so credit pages by comparing the answer with the passages.
        chunks = [c for c, _ in hits]
        used = self._passages_used(out, chunks)
        if not used:  # e.g. a Hindi answer shares no words with the English pages: use the model's marks
            used = [chunks[i] for i in sorted(marked) if 0 <= i < len(chunks)] or [chunks[0]]
        return out, used

    def _passages_used(self, answer, chunks):
        """For each sentence of the answer: the passage sharing most of its words, plus any that adds MIN_SHARED more."""
        texts = [_content_words(f"{c.heading} {c.text}") for c in chunks]
        used = set()
        for sentence in re.split(r"(?<=[.!?])\s+", answer):
            left = _content_words(sentence)
            while True:
                shared = [len(left & t) for t in texts]
                best = max(range(len(chunks)), key=lambda i: shared[i])
                if shared[best] < MIN_SHARED:
                    break
                used.add(best)
                left -= texts[best]
        return [chunks[i] for i in sorted(used)]

    def _to_english(self, message):
        if not self.llm.enabled:
            return message
        return self.llm.chat([{"role": "system", "content": "Translate the user's text to English. Reply with the translation only."},
                              {"role": "user", "content": message}], max_tokens=120)

    def _llm_urgent(self, message, session_id):
        """Ask the model about emergencies the rules missed. Returns True, False, or None if the check failed."""
        if not self.llm.enabled:
            return None
        hist = self.history.get(session_id) or []
        text = (f"Previous message: {hist[-1][0]}\n" if hist else "") + f"LATEST message: {message}"
        try:
            out = self.llm.chat([{"role": "system", "content": safety.TRIAGE_PROMPT}, {"role": "user", "content": text}],
                                max_tokens=10, timeout=10)
        except Exception as e:
            self.llm.last_error = self.llm.last_error or type(e).__name__
            # network / quota problems: the rules and the safety line still apply
            return None
        if not out:
            self.llm.last_error = "the model returned an empty reply"
        word = re.sub(r"[^A-Z]+", "_", out.upper()).strip("_")
        return True if word.startswith("URGENT") else False if word.startswith("NOT_URGENT") else None

    # ---------- main entry ----------
    def answer(self, message: str, session_id: str = "default") -> dict:
        message = (message or "").strip()
        lang = safety.detect_lang(message)
        result = {"type": None, "answer": "", "sources": [], "mode": "llm" if self.llm.enabled else "extractive"}

        # 1. Urgent warning symptoms come first. The rules see the raw message before any model call;
        #    the model can only add an urgent result, never cancel one.
        urgent = safety.is_urgent(message)
        english = message
        if lang != "en" and not urgent:
            try:
                english = self._to_english(message)
            except Exception:
                pass  # translation is down: carry on with the original text
            urgent = safety.is_urgent(english)
        if not urgent and self.llm.enabled:
            verdict = self._llm_urgent(message, session_id)
            result["urgent_check"] = "failed" if verdict is None else "ok"
            urgent = bool(verdict)
        if urgent:
            lead = safety.urgent_message(english if lang == "en" else message, lang)
            hits = [h for h in self.retriever.search(english + " urgent A&E 999", k=2) if h[1] >= MIN_SCORE]
            extra = ""
            if hits:
                extra_text, chunks = self._extractive(english, hits)
                if extra_text and lang == "en":
                    extra = "\n\nWhat the sources say: " + safety.redact_medicines(extra_text)
                result["sources"] = self._sources_for(chunks or [h[0] for h in hits])
            result.update(type="urgent", answer=lead + extra)
            return self._remember(session_id, message, result)

        # 2. Diagnosis / medicine / test-result requests are refused.
        kind = safety.refusal_kind(english)
        if kind:
            result.update(type="refusal", answer=safety.REFUSAL_MESSAGE[kind])
            return self._remember(session_id, message, result)

        # 3. Retrieve; if nothing relevant enough, say so instead of guessing.
        query = self._retrieval_query(english, session_id)
        hits = self.retriever.find(query, k=4)
        if not hits:
            result.update(type="not_found", answer=safety.NOT_FOUND_MESSAGE)
            return self._remember(session_id, message, result)

        # 4. Grounded answer (LLM if configured, else extractive), then the medicine filter.
        try:
            text, chunks = (self._generate(message, lang, hits, session_id) if self.llm.enabled
                            else self._extractive(query, hits, semantic=True))
        except Exception as e:  # network / quota problems fall back to extractive mode
            text, chunks = self._extractive(query, hits, semantic=True)
            result["mode"] = f"extractive (LLM error: {type(e).__name__})"
        text = safety.redact_medicines(text) if text else text
        if not text:
            result.update(type="not_found", answer=safety.NOT_FOUND_MESSAGE)
            return self._remember(session_id, message, result)
        result.update(type="answer", answer=text, sources=self._sources_for(chunks))
        return self._remember(session_id, message, result)

    def _remember(self, session_id, message, result):
        self.history[session_id] = (self.history[session_id] + [(message, result["answer"])])[-4:]
        if result["type"] != "urgent":  # added after saving, so the model doesn't see it repeated in the history
            result["answer"] += "\n\n" + safety.SAFETY_LINE.get(safety.detect_lang(message), safety.SAFETY_LINE["en"])
        return result

    def reset(self, session_id):
        self.history.pop(session_id, None)
