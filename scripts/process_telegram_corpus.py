"""Clean a Telegram JSONL export into corpus-friendly text files."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


def normalize_text(text: str) -> str:
    text = text.replace("\n", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def is_drop_text(text: str) -> bool:
    if not text:
        return True
    if re.fullmatch(r"https?://\S+", text):
        return True
    return False


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("-input-jsonl", required=True)
    parser.add_argument("-output-txt", required=True)
    parser.add_argument("-output-jsonl", required=True)
    args = parser.parse_args()

    in_path = Path(args.input_jsonl)
    txt_path = Path(args.output_txt)
    jsonl_path = Path(args.output_jsonl)
    txt_path.parent.mkdir(parents=True, exist_ok=True)
    jsonl_path.parent.mkdir(parents=True, exist_ok=True)

    kept = 0
    with in_path.open(encoding="utf-8") as src, txt_path.open("w", encoding="utf-8") as txt_out, jsonl_path.open(
        "w", encoding="utf-8"
    ) as jsonl_out:
        for line in src:
            row = json.loads(line)
            text = normalize_text(str(row.get("text") or ""))
            if is_drop_text(text):
                continue
            row["text"] = text
            jsonl_out.write(json.dumps(row, ensure_ascii=False) + "\n")
            txt_out.write(text + "\n")
            kept += 1

    print(f"kept_messages={kept}")
    print(f"txt={txt_path}")
    print(f"jsonl={jsonl_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
