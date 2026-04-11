"""Phonetic helpers for Kyrgyz morphology."""

from __future__ import annotations

VOWELS = set("аеёиоуыэюяөү")
VOICED = set("бвгджз")
VOICELESS = set("кпстфхцчшщ")
SONORANTS = set("йлмнңр")


def is_vowel(ch: str) -> bool:
    return ch.lower() in VOWELS


def is_voiced(ch: str) -> bool:
    return ch.lower() in VOICED


def is_voiceless(ch: str) -> bool:
    return ch.lower() in VOICELESS


def is_sonorant(ch: str) -> bool:
    return ch.lower() in SONORANTS


def restore_final_consonant_candidates(stem: str) -> list[str]:
    """Return a tiny ordered set of restoration candidates for final consonants."""
    if not stem:
        return []

    candidates: list[str] = [stem]
    last = stem[-1]
    if last == "т":
        candidates.append(stem[:-1] + "д")
    elif last == "к":
        candidates.append(stem[:-1] + "г")
    elif last == "п":
        candidates.append(stem[:-1] + "б")

    seen = set()
    ordered: list[str] = []
    for item in candidates:
        if item not in seen:
            seen.add(item)
            ordered.append(item)
    return ordered
