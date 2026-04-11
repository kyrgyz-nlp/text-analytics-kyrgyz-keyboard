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
