#!/usr/bin/env python3
"""Pair every recorded Model Hub response with the row for the same call in the vendor's console log.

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
SCORED = ("vai-1.3", "deepseek-v4-flash-model-hub")
MAX_START_GAP_SECONDS = 120


def recorded() -> list[dict]:
    files = {f"{s} run {n}": ROOT / "data" / s / f"run-{n}.jsonl" for s in (*SCORED, "vai-1.3-vendor-settings") for n in range(1, 7)}
    files |= {f"trial {f.stem}": f for f in (ROOT / "data/trials").glob("*.jsonl") if "openrouter" not in f.name and "retries" not in f.name}
    files["recall"] = ROOT / "data/recall/vai-1.3.jsonl"
    return [json.loads(line) | {"source": name} for name, f in files.items() if f.exists() for line in f.open()]


def write_csv(name: str, rows: list[dict]) -> None:
    out = ROOT / "console-log" / name
    out.parent.mkdir(exist_ok=True)
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0])
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("log", type=Path)
    a = ap.parse_args()
    log = [dict(zip(FIELDS, line.split("|"))) for line in a.log.read_text().splitlines()]
    started = {r["request_id"]: dt.datetime.strptime(r["console_started"], "%d/%m/%Y, %H:%M:%S").replace(tzinfo=VIETNAM) for r in log}
    source, pairs, missing = {}, {s: [] for s in SCORED}, []
    for m in recorded():
        start = dt.datetime.fromisoformat(m["finished_at"]) - dt.timedelta(seconds=m["seconds"])
        hits = [r for r in log if r["request_id"] not in source and (int(r["console_tokens_in"]), int(r["console_tokens_out"])) == (m["tokens_in"], m["tokens_out"])
                and abs((started[r["request_id"]] - start).total_seconds()) < MAX_START_GAP_SECONDS]
        series, _, run = m["source"].partition(" run ")
        scored = series in SCORED and run != "6"
        if not hits or (scored and len(hits) != 1):
            missing.append(m["source"])
            continue
        source[hits[0]["request_id"]] = m["source"] + (f" problem {m['problem']}" if "problem" in m else f" {m['lines']} lines")
        if scored:
            pairs[series].append({"run": m["run"], "problem": m["problem"], "answer": m["answer"], "expected": m["expected"], "correct": m["correct"],
                                  "client_started": start.astimezone(VIETNAM).strftime("%d/%m/%Y, %H:%M:%S"), "client_seconds": m["seconds"]}
                                 | {k: hits[0][k] for k in FIELDS})
    for series, rows in pairs.items():
        write_csv(f"{series}.csv", sorted(rows, key=lambda r: (r["run"], r["problem"])))
        print(f"{series}: {len(rows)}/150 scored responses found in the console log")
    write_csv("all-calls.csv", [{k: r[k] for k in FIELDS} | {"recorded_as": source.get(r["request_id"], "")} for r in log])
    print(f"all calls: {len(log)} rows, {len(source)} paired with a recorded response; recorded but not found: {missing}")


if __name__ == "__main__":
    main()
