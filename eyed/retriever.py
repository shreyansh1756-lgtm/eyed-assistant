"""Hybrid retriever over section-level chunks: topic check -> TF-IDF + word embeddings.

Embeddings find the right page when the wording differs, but they cannot tell that "Which phone has the
best display?" is not an eye question (the words are all in the pages). So `on_topic` decides whether to
look at all, and the scores only decide which passages to use.
"""
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .embeddings import WordSimilarity, load_vocab

ROOT = Path(__file__).resolve().parent.parent
MIN_SCORE = 0.12  # below this the best chunk is treated as "not in sources" (tuned on eval/questions.json)

STOP_EXTRA = ["eye", "eyes", "help", "does", "really", "good", "bad", "tell", "know", "want", "best", "quickly", "usually", "worry"]

# Everyday words people use -> words the source pages use. Keeps TF-IDF from missing obvious matches.
SYNONYMS = {
    r"\b(monitor|laptop|computer|pc|desktop|phone|mobile|tablet|ipad|device|devices|display)s?\b": "screen screens computer",
    r"\b(tired|tiredness|fatigue|fatigued|heavy|aching)\b": "strain tired fatigue",
    r"\b(itchy|gritty|burn|burns|burning|sting|stings|stinging|scratchy)\b": "symptoms itchy gritty burning",
    r"\b(gaming|gamer|gamers|video games?)\b": "video games screen",
    r"\b(ac|aircon|air-conditioned|air conditioning)\b": "air conditioning air-conditioned dry air",
    r"\b(night|bedtime|sleep|bed)\b": "bed sleep night",
    r"\b(spectacles|specs)\b": "glasses",
    r"\b(break|breaks|rest)\b": "breaks rest 20-20-20",
    r"\b(prevent|prevention|avoid|stop|reduce|ease|relieve|fix|treat|cure)\b": "prevent treat yourself self-care tips relief",
    r"\b(far|distance|how close|too close|position|height)\b": "distance arm's length eye level",
}
MIN_OVERLAP = 2  # best chunk must share at least this many content words with the question...
STRONG_SCORE = 0.25  # ...unless its similarity is at least this high
SEMANTIC_WEIGHT = 0.5  # hybrid score = TF-IDF + this * embedding similarity
MIN_SEMANTIC = 0.68  # an on-topic question needs at least this embedding match (tuned on eval/tuning.json)

# The question must be about eyes or sight, or about screen habits the pages cover (distance, breaks, bedtime).
EYE_TOPIC = re.compile(
    r"\b(eyes?|eye(lid|lash|ball|brow|sight|strain)s?|vision|visual|sight|blink(s|ing|ed)?|tears?|floaters?|"
    r"(contact )?lens(es)?|glasses|spectacles|specs|ophthalm\w*|optician|optometrist|squint(ing)?)\b", re.I)
SCREEN = r"(screens?|monitors?|computers?|laptops?|phones?|tablets?|displays?)"
HABIT = r"(how far|how close|too close|distance|arm'?s length|height|breaks?|before bed|bedtime|blue light|glare)"
SCREEN_HABIT = re.compile(rf"\b{SCREEN}\b.*\b{HABIT}\b|\b{HABIT}\b.*\b{SCREEN}\b|\b20[- ]20[- ]20\b|\bblue light\b", re.I)


def on_topic(query: str) -> bool:
    return bool(EYE_TOPIC.search(query) or SCREEN_HABIT.search(query))


@dataclass
class Chunk:
    source_id: str
    heading: str
    text: str


def load_sources():
    return {s["id"]: s for s in json.loads((ROOT / "sources.json").read_text())}


def _page_path(source_id: str) -> Path:
    # Default: the checked-in snapshot (what the test results were measured on).
    # Set EYED_LIVE_PAGES=1 to use pages downloaded by `python -m eyed.ingest` instead.
    live = ROOT / "data" / "pages" / f"{source_id}.md"
    use_live = os.getenv("EYED_LIVE_PAGES") == "1" and live.exists()
    return live if use_live else ROOT / "data" / "snapshot" / f"{source_id}.md"


def load_chunks(sources):
    chunks = []
    for sid in sources:
        md = _page_path(sid).read_text(encoding="utf-8")
        title = md.splitlines()[0].lstrip("# ").strip()
        current, buf = "Overview", []
        for line in md.splitlines()[1:]:
            if line.startswith("## "):
                if buf:
                    chunks.append(Chunk(sid, current, " ".join(buf).strip()))
                current, buf = line[3:].strip(), []
            elif line.strip():
                buf.append(line.strip())
        if buf:
            chunks.append(Chunk(sid, current, " ".join(buf).strip()))
        for c in chunks:
            if c.source_id == sid and not c.heading.startswith(title):
                c.heading = f"{title} - {c.heading}"
    return chunks


class Retriever:
    def __init__(self):
        self.sources = load_sources()
        self.chunks = load_chunks(self.sources)
        from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
        stop = list(ENGLISH_STOP_WORDS.union(STOP_EXTRA))
        self.vec = TfidfVectorizer(ngram_range=(1, 2), stop_words=stop, sublinear_tf=True)
        self.matrix = self.vec.fit_transform([f"{c.heading} {c.heading} {c.text}" for c in self.chunks])
        vocab = load_vocab()
        self.words = WordSimilarity(vocab, dict(zip(self.vec.get_feature_names_out(), self.vec.idf_))) if vocab else None
        self.chunk_vectors = [self.words.vectors(f"{c.heading} {c.text}") for c in self.chunks] if self.words else []

    @staticmethod
    def expand(query: str) -> str:
        extra = [v for pat, v in SYNONYMS.items() if re.search(pat, query, re.I)]
        return query + (" " + " ".join(extra) if extra else "")

    def content_overlap(self, query: str, chunk: "Chunk") -> int:
        analyzer = self.vec.build_analyzer()
        q = {t for t in analyzer(self.expand(query)) if " " not in t}
        c = {t for t in analyzer(f"{chunk.heading} {chunk.text}") if " " not in t}
        return len(q & c)

    def search(self, query: str, k: int = 4):
        q = self.vec.transform([self.expand(query)])
        sims = cosine_similarity(q, self.matrix)[0]
        order = sims.argsort()[::-1][:k]
        return [(self.chunks[i], float(sims[i])) for i in order if sims[i] > 0]

    def find(self, query: str, k: int = 4):
        """Passages that can answer the question, best first; empty means "not in my sources"."""
        if not on_topic(query):
            return []
        if self.words is None:  # no embedding model: TF-IDF only
            hits = [h for h in self.search(query, k) if h[1] >= MIN_SCORE]
            if hits and hits[0][1] < STRONG_SCORE and self.content_overlap(query, hits[0][0]) < MIN_OVERLAP:
                return []  # weak, one-word match (e.g. "lose weight" vs "lose vision")
            return hits
        semantic = self.words.scores(query, self.chunk_vectors)
        if semantic.max() < MIN_SEMANTIC:
            return []
        tfidf = cosine_similarity(self.vec.transform([self.expand(query)]), self.matrix)[0]
        score = tfidf + SEMANTIC_WEIGHT * semantic
        return [(self.chunks[i], float(score[i])) for i in score.argsort()[::-1][:k]]

    def sentence_scores(self, query: str, sentences, semantic: bool = False):
        scores = cosine_similarity(self.vec.transform([self.expand(query)]), self.vec.transform(sentences))[0]
        if semantic and self.words:
            scores = scores + SEMANTIC_WEIGHT * self.words.scores(query, [self.words.vectors(s) for s in sentences])
        return scores
