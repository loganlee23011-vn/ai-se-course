import re
import string
from typing import List
from collections import Counter


class TextAnalyser:
    """Simple text analysis utilities for the lab."""

    def word_count(self, text: str) -> int:
        """Return the number of words in text."""
        if not text or not text.strip():
            return 0
        words = re.findall(r"\b\w+\b", text)
        return len(words)

    def sentence_count(self, text: str) -> int:
        """Return the number of sentences in text."""
        if not text or not text.strip():
            return 0
        # Split on sentence terminators; treat runs of terminators as one.
        parts = re.split(r'[.?!]+', text)
        # Count non-empty trimmed parts as sentences
        sentences = [p for p in (p.strip() for p in parts) if p]
        return len(sentences) if sentences else 1

    def average_word_length(self, text: str) -> float:
        """Return the average length of words in text; raises ValueError for empty input."""
        if not text or not text.strip():
            raise ValueError("empty input")
        tokens = text.split()
        words: List[str] = []
        for t in tokens:
            w = t.strip(string.punctuation)
            if w:
                words.append(w)
        if not words:
            raise ValueError("no words in input")
        total = sum(len(w) for w in words)
        return total / len(words)

    def most_frequent_word(self, text: str) -> str:
        """Return the most frequent word in text (lowercased); raises ValueError for empty input."""
        if not text or not text.strip():
            raise ValueError("empty input")
        tokens = text.split()
        words: List[str] = []
        for t in tokens:
            w = t.strip(string.punctuation).lower()
            if w:
                words.append(w)
        if not words:
            raise ValueError("no words in input")
        counter = Counter(words)
        most, _ = counter.most_common(1)[0]
        return most
