"""Small, dependency-light retriever: section-level chunks + TF-IDF cosine similarity.

Why TF-IDF instead of embeddings: 8 short pages, runs on any laptop in milliseconds,
no model download, easy to explain and debug. Scores are also a usable
"is this in my sources?" signal (see MIN_SCORE).
"""
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).resolve().parent.parent
MIN_SCORE = 0.12  # below this the best chunk is treated as "not in sources" (tuned on eval/questions.json)

STOP_EXTRA = ["eye", "eyes", "help", "does", "really", "good", "bad", "tell", "know", "want", "best", "quickly", "usually", "worry"]

# Everyday words people use -> words the source pages use. Keeps TF-IDF from missing obvious matches.
SYNONYMS = {
    r"\b(monitor|laptop|computer|pc|desktop|phone|mobile|tablet|ipad|device|devices|display)s?\b": "screen screens computer",
    r"\b(tired|tiredness|fatigue|fatigued|heavy|aching)\b": "strain tired fatigue",
    r"\b(itchy|gritty|burning|stinging|scratchy)\b": "symptoms itchy gritty burning",
    r"\b(ac|aircon|air-conditioned|air conditioning)\b": "air conditioning air-conditioned dry air",
    r"\b(night|bedtime|sleep|bed)\b": "bed sleep night",
    r"\b(spectacles|specs)\b": "glasses",
    r"\b(break|breaks|rest)\b": "breaks rest 20-20-20",
    r"\b(prevent|prevention|avoid|stop|reduce|ease|relieve|fix|treat|cure)\b": "prevent treat yourself self-care tips relief",
    r"\b(far|distance|how close|too close|position|height)\b": "distance arm's length eye level",
}
MIN_OVERLAP = 2  # best chunk must share at least this many content words with the question...
STRONG_SCORE = 0.25  # ...unless its similarity is at least this high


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
