#!/usr/bin/env python3
"""Chấm lại toàn bộ câu trả lời từ du-lieu/, không cần mạng hay thư viện ngoài: python3 cham_lai.py"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def last_boxed_integer(text):
    found = re.findall(r"\\boxed\s*\{((?:[^{}]|\{[^{}]*\})*)\}", text)
    if not found:
        return None
    inner = re.sub(r"\\(?:text|mathrm|mathbf)\s*\{([^{}]*)\}", r"\1", found[-1])
    digits = re.sub(r"[\s,$]|\\[,;!]", "", inner)
    return int(digits) if re.fullmatch(r"\d{1,4}", digits) else None


def main():
    answers = {p["cau"]: p["dap_an"] for p in json.loads((ROOT / "prompt/prompt.json").read_text())["tung_cau"]}
    for folder in sorted(p for p in (ROOT / "du-lieu").iterdir() if p.is_dir() and p.name != "chay-thu"):
        print(folder.name)
        for file in sorted(folder.glob("luot-*.jsonl")):
            rows = [json.loads(line) for line in file.open()]
            right = [last_boxed_integer(r["text"]) == answers[r["cau"]] for r in rows]
            short = [ok for ok, r in zip(right, rows) if r["out"] < 5000]
            changed = sum(ok != r["dung"] for ok, r in zip(right, rows))
            print(f"  {file.stem}: đúng {sum(right)}/{len(rows)}, dưới 5.000 token {sum(short)}/{len(short)}, "
                  f"từ 5.000 trở lên {sum(right) - sum(short)}/{len(rows) - len(short)}, "
                  f"hết token {sum(r['finish'] == 'length' for r in rows)}, lệch với điểm đã ghi {changed}")


if __name__ == "__main__":
    main()
