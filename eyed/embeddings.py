"""Word-embedding similarity (spaCy en_core_web_md, 300-d vectors), used to rank passages by meaning.

Each content word of the question is matched to its closest word in the passage, so "rinse" finds "wash"
and "specks" finds "dots". Rare words count more than common ones.
If the model is not installed the app still runs on TF-IDF alone. EYED_SEMANTIC=0 turns it off.
"""
import os
import re

import numpy as np
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

MODEL = "en_core_web_md"
STOP = set(ENGLISH_STOP_WORDS) | {"help", "does", "really", "good", "bad", "tell", "know", "want", "best",
                                  "feel", "feeling", "like", "use", "using"}


def load_vocab():
    if os.getenv("EYED_SEMANTIC", "1") == "0":
        return None
    try:
        import spacy
        return spacy.load(MODEL, exclude=["tagger", "parser", "ner", "lemmatizer", "attribute_ruler"]).vocab
    except (ImportError, OSError):
        return None


class WordSimilarity:
    def __init__(self, vocab, idf):
        self.vocab, self.idf, self.max_idf = vocab, idf, max(idf.values())

    @staticmethod
    def words(text):
        return [w for w in dict.fromkeys(re.findall(r"[a-z]+", text.lower())) if w not in STOP and len(w) > 1]

    def vectors(self, text):
        m = np.array([self.vocab[w].vector for w in self.words(text)], dtype=float).reshape(-1, 300)
        norm = np.linalg.norm(m, axis=1, keepdims=True)
        return m / np.where(norm == 0, 1, norm)

    def scores(self, query, passages):
        """0..1 per passage (each passage given as vectors())."""
        words = self.words(query)
        if not words:
            return np.zeros(len(passages))
        # "eye" is in every page, so it says little about which one fits.
        weights = np.array([1.0 if w in ("eye", "eyes") else self.idf.get(w, self.max_idf) for w in words])
        qv = self.vectors(query)
        return np.array([float((np.clip((qv @ p.T).max(axis=1), 0, 1) * weights).sum() / weights.sum()) if len(p) else 0.0
                         for p in passages])
