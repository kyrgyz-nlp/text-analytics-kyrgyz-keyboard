import json
import subprocess
import sys
from pathlib import Path


def test_clean_telegram_jsonl_to_txt(tmp_path):
    src = tmp_path / "chat.jsonl"
    out_txt = tmp_path / "clean.txt"
    out_jsonl = tmp_path / "clean.jsonl"

    rows = [
        {"id": 1, "text": "Салам\nдүйнө"},
        {"id": 2, "text": ""},
        {"id": 3, "text": "https://t.me/devkurultay"},
        {"id": 4, "text": "  Фонддор жөнүндө  "},
    ]
    with src.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    subprocess.run(
        [
            sys.executable,
            "scripts/process_telegram_corpus.py",
            "-input-jsonl",
            str(src),
            "-output-txt",
            str(out_txt),
            "-output-jsonl",
            str(out_jsonl),
        ],
        check=True,
    )

    assert out_txt.exists()
    assert out_jsonl.exists()

    text_lines = out_txt.read_text(encoding="utf-8").splitlines()
    assert text_lines == ["Салам дүйнө", "Фонддор жөнүндө"]

