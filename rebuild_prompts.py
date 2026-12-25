#!/usr/bin/env python3
"""Download the problems from MathArena, rebuild the exact prompts and compare SHA-256 with prompts/prompts.json: python3 rebuild_prompts.py [output folder]"""
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

URL = "https://datasets-server.huggingface.co/rows?dataset=MathArena%2Faime_2025&config=default&split=train&offset=0&length=30"


def main():
    saved = json.loads((Path(__file__).resolve().parent / "prompts/prompts.json").read_text())
    want = {p["problem"]: p["sha256"] for p in saved["problems"]}
    rows = [r["row"] for r in json.load(urllib.request.urlopen(URL, timeout=60))["rows"]]
    prompts = {r["problem_idx"]: saved["template"].format(problem=r["problem"]) for r in rows}
    same = [i for i, text in prompts.items() if hashlib.sha256(text.encode()).hexdigest() == want.get(i)]
    print(f"{len(same)}/{len(want)} prompts match the SHA-256 of what was sent")
    if len(sys.argv) > 1:
        out = Path(sys.argv[1])
        out.mkdir(parents=True, exist_ok=True)
        for i, text in prompts.items():
            (out / f"problem-{i:02}.txt").write_text(text)
    return 0 if len(same) == len(want) else 1


if __name__ == "__main__":
    sys.exit(main())
