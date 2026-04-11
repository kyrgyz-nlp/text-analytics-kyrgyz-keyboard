"""Rule-based Kyrgyz lemmatization helpers."""

from __future__ import annotations

from dataclasses import dataclass

from scripts.kyr_phonetics import is_vowel, restore_final_consonant_candidates

PLURAL_SUFFIXES = (
    "лар",
    "лер",
    "лор",
    "лөр",
    "дар",
    "дер",
    "дор",
    "дөр",
    "тар",
    "тер",
    "тор",
    "төр",
)

CASE_SUFFIXES = (
    ("нун", "genitive"),
    ("нүн", "genitive"),
    ("нин", "genitive"),
    ("нын", "genitive"),
    ("дун", "genitive"),
    ("дүн", "genitive"),
    ("дин", "genitive"),
    ("дын", "genitive"),
    ("тун", "genitive"),
    ("түн", "genitive"),
    ("тин", "genitive"),
    ("тын", "genitive"),
    ("дан", "ablative"),
    ("ден", "ablative"),
    ("дон", "ablative"),
    ("дөн", "ablative"),
    ("тан", "ablative"),
    ("тен", "ablative"),
    ("тон", "ablative"),
    ("төн", "ablative"),
    ("нан", "ablative"),
    ("нен", "ablative"),
    ("га", "dative"),
    ("ге", "dative"),
    ("го", "dative"),
    ("гө", "dative"),
    ("ка", "dative"),
    ("ке", "dative"),
    ("ко", "dative"),
    ("кө", "dative"),
    ("ды", "accusative"),
    ("ди", "accusative"),
    ("ду", "accusative"),
    ("дү", "accusative"),
    ("ты", "accusative"),
    ("ти", "accusative"),
    ("ту", "accusative"),
    ("тү", "accusative"),
    ("да", "locative"),
    ("де", "locative"),
    ("до", "locative"),
    ("дө", "locative"),
    ("та", "locative"),
    ("те", "locative"),
    ("то", "locative"),
    ("тө", "locative"),
)

POSSESSIVE_SUFFIXES = (
    ("ыбыз", "possessive"),
    ("ибиз", "possessive"),
    ("убуз", "possessive"),
    ("үбүз", "possessive"),
    ("ыңар", "possessive"),
    ("иңер", "possessive"),
    ("уңар", "possessive"),
    ("үңөр", "possessive"),
    ("лары", "possessive"),
    ("лери", "possessive"),
    ("ым", "possessive"),
    ("им", "possessive"),
    ("ум", "possessive"),
    ("үм", "possessive"),
    ("ың", "possessive"),
    ("иң", "possessive"),
    ("уң", "possessive"),
    ("үң", "possessive"),
    ("ы", "possessive"),
    ("и", "possessive"),
    ("у", "possessive"),
    ("ү", "possessive"),
    ("сы", "possessive"),
    ("си", "possessive"),
    ("су", "possessive"),
    ("сү", "possessive"),
)


@dataclass(frozen=True)
class AnalysisResult:
    surface: str
    lemma: str
    breakdown: str
    confidence: str
    rule_path: str


def _strip_matches(word: str, suffixes: tuple[tuple[str, str], ...]) -> list[tuple[str, str, str]]:
    matches: list[tuple[str, str, str]] = []
    for suffix, label in sorted(suffixes, key=lambda item: len(item[0]), reverse=True):
        if word.endswith(suffix) and len(word) > len(suffix) + 1:
            matches.append((word[: -len(suffix)], label, suffix))
    return matches


def _strip_plural(word: str) -> list[tuple[str, str, str]]:
    matches: list[tuple[str, str, str]] = []
    for suffix in PLURAL_SUFFIXES:
        if word.endswith(suffix) and len(word) > len(suffix) + 1:
            matches.append((word[: -len(suffix)], "plural", suffix))
    return matches


def _stem_candidates(stem: str, tags: list[tuple[str, str]]) -> list[str]:
    candidates = restore_final_consonant_candidates(stem)

    # Borrowed words can surface with an epenthetic high vowel before plural/case.
    if any(label == "plural" for label, _ in tags) and len(stem) >= 2:
        if stem[-1] in {"ы", "и", "у", "ү"} and not is_vowel(stem[-2]):
            candidates.append(stem[:-1])

    ordered: list[str] = []
    seen = set()
    for item in candidates:
        if item and item not in seen:
            seen.add(item)
            ordered.append(item)
    return ordered


def _choose_lemma(stem: str, tags: list[tuple[str, str]]) -> tuple[str, str]:
    candidates = _stem_candidates(stem, tags)
    if not candidates:
        return stem, "low"

    if len(candidates) == 1:
        return candidates[0], "high"

    # Prefer candidates that retain final consonants over stripped-vowel forms.
    best = sorted(candidates, key=lambda x: (x.endswith(("ы", "и", "у", "ү")), -len(x)))[0]
    confidence = "high" if candidates[0] == best else "medium"
    return best, confidence


def _format_breakdown(tags: list[tuple[str, str]]) -> str:
    ordered = list(reversed(tags))
    return " + ".join(f"{label}={suffix}" for label, suffix in ordered) if ordered else "base"


def _analysis_score(stem: str, tags: list[tuple[str, str]]) -> int:
    score = len(tags) * 10 + sum(len(suffix) for _, suffix in tags)
    has_possessive = any(label == "possessive" for label, _ in tags)
    for label, suffix in tags:
        if label == "plural" and suffix[0] in {"д", "т"}:
            if stem.endswith(suffix[0]):
                score += 8
            else:
                score -= 2 if has_possessive else 12
    score += len(stem)
    return score


def analyze_word(word: str) -> AnalysisResult:
    """Analyze one surface form and return a conservative lemma candidate."""
    surfaces: list[tuple[str, list[tuple[str, str]], str]] = [(word, [], "base")]

    expanded: list[tuple[str, list[tuple[str, str]], str]] = []
    for stem, tags, path in surfaces:
        expanded.append((stem, tags, path))
        case_matches = _strip_matches(stem, CASE_SUFFIXES)
        for new_stem, label, suffix in case_matches:
            expanded.append((new_stem, tags + [(label, suffix)], f"{path}+case"))

    expanded2: list[tuple[str, list[tuple[str, str]], str]] = []
    for stem, tags, path in expanded:
        expanded2.append((stem, tags, path))
        poss_matches = _strip_matches(stem, POSSESSIVE_SUFFIXES)
        for new_stem, label, suffix in poss_matches:
            if len(suffix) == 1 and not any(existing_label == "genitive" for existing_label, _ in tags):
                continue
            expanded2.append((new_stem, tags + [(label, suffix)], f"{path}+poss"))

    expanded3: list[tuple[str, list[tuple[str, str]], str]] = []
    for stem, tags, path in expanded2:
        expanded3.append((stem, tags, path))
        plural_matches = _strip_plural(stem)
        for new_stem, label, suffix in plural_matches:
            expanded3.append((new_stem, tags + [(label, suffix)], f"{path}+plural"))

    scored: list[tuple[int, str, list[tuple[str, str]], str, str]] = []
    for stem, tags, path in expanded3:
        lemma, confidence = _choose_lemma(stem, tags)
        scored.append((_analysis_score(stem, tags), stem, tags, path, lemma))

    scored.sort(key=lambda item: item[0], reverse=True)
    _, stem, tags, path, lemma = scored[0]
    confidence = _choose_lemma(stem, tags)[1]

    best_score = scored[0][0]
    competing = [item for item in scored[1:] if item[4] != lemma]
    if confidence == "high" and competing:
        next_score = competing[0][0]
        if best_score - next_score <= 5:
            confidence = "medium"

    return AnalysisResult(
        surface=word,
        lemma=lemma,
        breakdown=_format_breakdown(tags),
        confidence=confidence,
        rule_path=path,
    )
