from scripts.kyr_lemma_rules import analyze_word


def test_modules_import():
    assert callable(analyze_word)
