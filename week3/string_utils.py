"""Utility string functions used in tests."""

from typing import Any


def is_palindrome(s: str) -> bool:
    """Return True if s is a palindrome (case-insensitive, spaces ignored)."""
    if not isinstance(s, str):
        raise TypeError("s must be a string")
    normalized = "".join(ch.lower() for ch in s if ch != " ")
    return normalized == normalized[::-1]


def count_words(s: str) -> int:
    """Return the number of words in s separated by whitespace."""
    if not isinstance(s, str):
        raise TypeError("s must be a string")
    parts = s.split()
    return len(parts)


def truncate(s: str, max_length: int) -> str:
    """Truncate s to max_length characters and append '...' if truncated."""
    if not isinstance(s, str):
        raise TypeError("s must be a string")
    if not isinstance(max_length, int):
        raise TypeError("max_length must be an int")
    if max_length < 0:
        raise ValueError("max_length must be non-negative")
    if len(s) <= max_length:
        return s
    return s[:max_length] + "..."


def slugify(text: str) -> str:
    """Convert a string to a URL-safe slug."""
    import re
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[\s_-]+', '-', text)
    return re.sub(r'^-+|-+$', '', text)