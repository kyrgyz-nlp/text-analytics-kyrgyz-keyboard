import csv
import subprocess
import sys

from scripts.kyr_lemma_rules import PLURAL_SUFFIXES, analyze_word
from scripts.kyr_phonetics import (
    is_sonorant,
    is_voiced,
    is_voiceless,
    is_vowel,
    restore_final_consonant_candidates,
)


def test_modules_import():
    assert callable(analyze_word)


def test_phonetics_groups():
    assert is_vowel("а")
    assert not is_vowel("ф")
    assert is_voiced("б")
    assert is_voiceless("п")
    assert is_sonorant("н")


def test_restore_final_consonant_candidates():
    assert "фонд" in restore_final_consonant_candidates("фонд")
    assert "фонд" in restore_final_consonant_candidates("фонт")


def test_plural_suffix_inventory_complete():
    assert set(PLURAL_SUFFIXES) == {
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
    }


def test_analyze_fonddordun_chain():
    result = analyze_word("фонддордун")
    assert result.lemma == "фонд"
    assert result.confidence == "high"
    assert "plural=дор" in result.breakdown
    assert "genitive=дун" in result.breakdown


def test_analyze_fondunun_chain():
    result = analyze_word("фондунун")
    assert result.lemma == "фонд"
    assert result.confidence == "high"
    assert "possessive" in result.breakdown
    assert "genitive" in result.breakdown


def test_analyze_other_examples():
    expected = {
        "фракциясынын": "фракция",
        "фактыларды": "факт",
        "кафелерге": "кафе",
        "телефондорумдан": "телефон",
    }
    for surface, lemma in expected.items():
        result = analyze_word(surface)
        assert result.lemma == lemma


def test_fon_and_fond_not_conflated():
    result = analyze_word("фондунун")
    assert result.lemma == "фонд"
    assert result.confidence == "high"


def test_dubious_restoration_does_not_force_wrong_lemma():
    result = analyze_word("фондордун")
    assert result.lemma in {"фондор", "фонд"}
    assert result.confidence in {"medium", "low"}


def test_single_letter_possessive_is_not_overused():
    result = analyze_word("айфонду")
    assert result.lemma == "айфон"


def test_cli_writes_tsv_outputs(tmp_path):
    input_path = tmp_path / "f_words.txt"
    lemmas_path = tmp_path / "f_lemmas.tsv"
    ambiguous_path = tmp_path / "f_ambiguous.tsv"
    unresolved_path = tmp_path / "f_unresolved.tsv"

    input_path.write_text(
        "фондунун\nфондордун\nфактыларды\n",
        encoding="utf-8",
    )

    subprocess.run(
        [
            sys.executable,
            "scripts/f_lemmatizer.py",
            "-input",
            str(input_path),
            "-lemmas-out",
            str(lemmas_path),
            "-ambiguous-out",
            str(ambiguous_path),
            "-unresolved-out",
            str(unresolved_path),
        ],
        check=True,
    )

    assert lemmas_path.exists()
    assert ambiguous_path.exists()
    assert unresolved_path.exists()

    with lemmas_path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))

    assert any(row["surface"] == "фондунун" and row["lemma"] == "фонд" for row in rows)
    assert any(row["surface"] == "фактыларды" and row["lemma"] == "факт" for row in rows)
