#!/usr/bin/env python3
"""Pair every recorded response with the row for the same call in the vendor's console log.

The log is the Logs table of the Viettel AI Model Hub console, one call per line, fields separated by "|".
A pair needs equal token counts and start times less than two minutes apart, and must be unique.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VIETNAM = dt.timezone(dt.timedelta(hours=7))
FIELDS = ["console_model", "request_id", "credits", "console_tokens_in", "console_tokens_out", "console_seconds", "console_started", "status"]
MODELS = {"vai-1.3": "VAI 1.3", "deepseek-v4-flash-model-hub": "DeepSeek V4 Flash"}
MAX_START_GAP_SECONDS = 120


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("log", type=Path)
    a = ap.parse_args()
    log = [dict(zip(FIELDS, line.split("|"))) for line in a.log.read_text().splitlines()]
    for r in log:
        r["at"] = dt.datetime.strptime(r["console_started"], "%d/%m/%Y, %H:%M:%S").replace(tzinfo=VIETNAM)
    for series, model in MODELS.items():
        mine = [json.loads(line) for run in range(1, 6) for line in (ROOT / "data" / series / f"run-{run}.jsonl").open()]
        pool, pairs = [r for r in log if r["console_model"] == model], []
        for m in sorted(mine, key=lambda m: (m["run"], m["problem"])):
            start = dt.datetime.fromisoformat(m["finished_at"]) - dt.timedelta(seconds=m["seconds"])
            hits = [r for r in pool if (int(r["console_tokens_in"]), int(r["console_tokens_out"])) == (m["tokens_in"], m["tokens_out"])
                    and abs((r["at"] - start).total_seconds()) < MAX_START_GAP_SECONDS]
            if len(hits) != 1:
                print(f"  {series} run {m['run']} problem {m['problem']}: {len(hits)} candidate rows")
                continue
            pool.remove(hits[0])
            pairs.append({"run": m["run"], "problem": m["problem"], "answer": m["answer"], "expected": m["expected"], "correct": m["correct"],
                          "client_started": start.astimezone(VIETNAM).strftime("%d/%m/%Y, %H:%M:%S"), "client_seconds": m["seconds"]}
                         | {k: hits[0][k] for k in FIELDS})
        out = ROOT / "console-log" / f"{series}.csv"
        out.parent.mkdir(exist_ok=True)
        with out.open("w", newline="") as f:
            w = csv.DictWriter(f, pairs[0])
            w.writeheader()
            w.writerows(pairs)
        print(f"{series}: {len(pairs)}/{len(mine)} responses found in the console log")


if __name__ == "__main__":
    main()
