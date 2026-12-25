#!/usr/bin/env python3
"""Regrade every recorded response from data/, offline and with the standard library only: python3 regrade.py"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SHORT_LIMIT_TOKENS = 5000


def last_boxed_integer(text):
    found = re.findall(r"\\boxed\s*\{((?:[^{}]|\{[^{}]*\})*)\}", text)
    if not found:
        return None
    inner = re.sub(r"\\(?:text|mathrm|mathbf)\s*\{([^{}]*)\}", r"\1", found[-1])
    digits = re.sub(r"[\s,$]|\\[,;!]", "", inner)
    return int(digits) if re.fullmatch(r"\d{1,4}", digits) else None


def main():
    expected = {p["problem"]: p["answer"] for p in json.loads((ROOT / "prompts/prompts.json").read_text())["problems"]}
    for folder in sorted(p for p in (ROOT / "data").iterdir() if p.is_dir() and p.name not in ("trials", "recall")):
        print(folder.name)
        for file in sorted(folder.glob("run-*.jsonl")):
            rows = [json.loads(line) for line in file.open()]
            right = [last_boxed_integer(r["text"]) == expected[r["problem"]] for r in rows]
            short = [ok for ok, r in zip(right, rows) if r["tokens_out"] < SHORT_LIMIT_TOKENS]
            changed = sum(ok != r["correct"] for ok, r in zip(right, rows))
            models = sorted({r["model_reported"] for r in rows})
            print(f"  {file.stem}: {sum(right)}/{len(rows)} right, {sum(short)}/{len(short)} under {SHORT_LIMIT_TOKENS} tokens, "
                  f"{sum(right) - sum(short)}/{len(rows) - len(short)} at or above, "
                  f"{sum(r['finish'] == 'length' for r in rows)} hit the token limit, {changed} differ from the recorded grade"
                  + (f", answered by {models}" if len(models) > 1 else ""))


if __name__ == "__main__":
    main()
