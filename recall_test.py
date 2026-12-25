#!/usr/bin/env python3
"""Check whether a model still knows eight numbers from the top of a prompt after reading thousands of filler tokens.

Results go to data/recall/<series>.jsonl. Reasoning is off so the model cannot copy the numbers down first.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import json
import os
import random
import re
import sys
import threading
import time
from pathlib import Path

import httpx

from run_aime import ROOT, ask

NAMES = ["An", "Bình", "Chi", "Dũng", "Giang", "Hà", "Khánh", "Lan"]
FILLER_WORDS = "sông núi ruộng vườn chợ cầu đường làng phố biển đảo rừng suối đồi bến ga trường lớp sách vở bút bàn ghế cửa sân mái tường gạch ngói tre".split()
RETRY_WAITS_SECONDS = (10, 30, 60, 120)


def build_prompt(lines: int, rng: random.Random, codes: dict[str, int]) -> str:
    head = "Mã số của tám người:\n" + "\n".join(f"{n}: {v}" for n, v in codes.items())
    filler = "\n".join(" ".join(rng.choice(FILLER_WORDS) for _ in range(12)) for _ in range(lines))
    return (f"{head}\n\nĐoạn chữ dưới đây không có nghĩa, chỉ cần đọc qua:\n{filler}\n\n"
            "Bây giờ ghi lại mã số của cả tám người, mỗi người một dòng theo dạng Tên: số.")


def score(text: str, codes: dict[str, int]) -> int:
    found = {n: re.findall(rf"{n}\W{{0,6}}(\d{{3}})\b", text) for n in codes}
    return sum(bool(found[n]) and int(found[n][-1]) == v for n, v in codes.items())


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--series", required=True)
    ap.add_argument("--base", default="https://viettelai.vn/model-as-a-service/v1")
    ap.add_argument("--model", default="VAI-1.3")
    ap.add_argument("--key-env", default="MODELHUB_KEY")
    ap.add_argument("--provider", help="pin one OpenRouter provider")
    ap.add_argument("--lines", type=int, nargs="+", default=[100, 300, 1000], help="filler lines, 12 words each")
    ap.add_argument("--repeats", type=int, default=5)
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    key = os.environ.get(a.key_env, "").strip() or sys.exit(f"Set {a.key_env} first")
    out = ROOT / "data/recall" / f"{a.series}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    done = {(r["lines"], r["repeat"]) for r in map(json.loads, out.read_text().splitlines())} if out.exists() else set()
    client = httpx.Client(headers={"Authorization": f"Bearer {key}"}, timeout=httpx.Timeout(900, connect=20))
    lock = threading.Lock()

    def one(lines: int, repeat: int) -> None:
        rng = random.Random(f"doc-{lines}-{repeat}")
        codes = dict(zip(NAMES, rng.sample(range(100, 1000), len(NAMES))))
        body = {"model": a.model, "messages": [{"role": "user", "content": build_prompt(lines, rng, codes)}], "temperature": 1.0,
                "top_p": 0.95, "max_tokens": 32000, "stream": True, "stream_options": {"include_usage": True}}
        if a.provider:
            body |= {"provider": {"only": [a.provider], "allow_fallbacks": False}, "reasoning": {"enabled": False}}
        else:
            body["chat_template_kwargs"] = {"enable_thinking": False}
        for wait in (*RETRY_WAITS_SECONDS, None):
            try:
                got = ask(client, a.base + "/chat/completions", body)
                break
            except httpx.HTTPError as err:
                print(f"ERROR {lines} lines, repeat {repeat}: {str(err)[:120]}", file=sys.stderr, flush=True)
                if wait is None:
                    return
                time.sleep(wait)
        row = {"lines": lines, "repeat": repeat, "codes": codes, "recalled": score(got["text"], codes), "finish": got["finish"],
               "tokens_in": got["usage"]["prompt_tokens"], "tokens_out": got["usage"]["completion_tokens"], "seconds": got["seconds"],
               "id": got["id"], "finished_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "text": got["text"]}
        with lock, out.open("a") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"{a.series} {lines:5} lines, repeat {repeat}: {row['recalled']}/8 recalled after {row['tokens_in']} tokens", flush=True)

    with cf.ThreadPoolExecutor(a.workers) as pool:
        list(pool.map(lambda job: one(*job), [(n, t) for n in a.lines for t in range(1, a.repeats + 1) if (n, t) not in done]))


if __name__ == "__main__":
    main()
