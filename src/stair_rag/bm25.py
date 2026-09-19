from __future__ import annotations

import math
import re

TOKEN = re.compile(r"[a-z0-9]+(?:'[a-z0-9]+)?", re.I)


def tokenize(text: str) -> list[str]:
    return [m.group(0).lower() for m in TOKEN.finditer(text or "")]


class BM25:
    """Okapi BM25 over an in-memory corpus. k1=1.2, b=0.75."""

    def __init__(self, documents: list[str], k1: float = 1.2, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self.docs = [tokenize(doc) for doc in documents]
        self.n = len(self.docs)
        self.avgdl = (sum(len(d) for d in self.docs) / self.n) if self.n else 0.0
        df: dict[str, int] = {}
        for doc in self.docs:
            for term in set(doc):
                df[term] = df.get(term, 0) + 1
        self.idf = {
            term: math.log(1 + (self.n - freq + 0.5) / (freq + 0.5))
            for term, freq in df.items()
        }

    def scores(self, query: str) -> list[float]:
        q = tokenize(query)
        out = [0.0] * self.n
        if not q or not self.n:
            return out
        for i, doc in enumerate(self.docs):
            dl = len(doc) or 1
            tf: dict[str, int] = {}
            for term in doc:
                tf[term] = tf.get(term, 0) + 1
            score = 0.0
            for term in q:
                if term not in tf:
                    continue
                idf = self.idf.get(term, 0.0)
                freq = tf[term]
                denom = freq + self.k1 * (1 - self.b + self.b * dl / (self.avgdl or 1.0))
                score += idf * (freq * (self.k1 + 1) / denom)
            out[i] = score
        return out
