#!/usr/bin/env python3
"""Rebuild responses/, results/ and SHA256SUMS from data/: python3 render.py"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VIETNAM = dt.timezone(dt.timedelta(hours=7))
TITLES = {
    "vai-1.3": "VAI-1.3, Viettel AI Model Hub",
    "vai-1.3-vendor-settings": "VAI-1.3, Viettel AI Model Hub, settings from the vendor's sample code",
    "deepseek-v4-flash-model-hub": "DeepSeek-V4-Flash, Viettel AI Model Hub",
    "deepseek-v4-flash-openrouter": "DeepSeek-V4-Flash, OpenRouter (DeepInfra)",
    "nemotron-3-super-openrouter": "Nemotron 3 Super, OpenRouter (DeepInfra)",
    "gpt-oss-120b-openrouter": "gpt-oss-120b, OpenRouter (DeepInfra)",
}


def times(row: dict) -> tuple[str, str]:
    end = dt.datetime.fromisoformat(row["finished_at"]).astimezone(VIETNAM)
    return tuple(t.isoformat(sep=" ", timespec="seconds") for t in (end - dt.timedelta(seconds=row["seconds"]), end))


def readable(row: dict, title: str, config: dict) -> str:
    start, end = times(row)
    head = {"series": title, "model reported by the API": row["model_reported"], "request id": row.get("id") or "not recorded", "run": row["run"],
            "problem": row["problem"], "started": start, "finished": end, "tokens in": row["tokens_in"], "tokens out": row["tokens_out"],
            "finish_reason": row["finish"], "temperature": config["temperature"], "top_p": config["top_p"] or "API default",
            "max_tokens": config["max_tokens"], "system prompt": config.get("system") or "none", "answer": row["answer"],
            "expected": row["expected"], "correct": "yes" if row["correct"] else "no"}
    return "\n".join([*(f"{k}: {v}" for k, v in head.items()), "", "===== REASONING =====", row["thinking"], "", "===== RESPONSE =====", row["text"], ""])


def table(name: str, title: str, rows: list[dict]) -> str:
    out = [f"# {title}", "", "Times are UTC+7, recorded by the client. Start is the finish time minus the time spent receiving the response.", ""]
    for run in sorted({r["run"] for r in rows}):
        part = [r for r in rows if r["run"] == run]
        note = "" if len(part) == 30 else ", partial run"
        out += [f"## Run {run}: {sum(r['correct'] for r in part)} of {len(part)} right{note}", "",
                "| Problem | Started | Finished | Tokens in | Tokens out | finish_reason | Answer | Expected | Correct | Full text |",
                "| ---: | --- | --- | ---: | ---: | --- | ---: | ---: | --- | --- |"]
        for r in part:
            start, end = (t[:19] for t in times(r))
            out.append(f"| {r['problem']} | {start} | {end} | {r['tokens_in']} | {r['tokens_out']} | {r['finish']} | "
                       f"{'none' if r['answer'] is None else r['answer']} | {r['expected']} | {'yes' if r['correct'] else 'no'} | "
                       f"[open](../responses/{name}/run-{run}/problem-{r['problem']:02}.txt) |")
        out.append("")
    return "\n".join(out)


def main() -> None:
    for folder in ("responses", "results"):
        shutil.rmtree(ROOT / folder, ignore_errors=True)
        (ROOT / folder).mkdir()
    for name, title in TITLES.items():
        data = ROOT / "data" / name
        if not data.exists():
            continue
        config = json.loads((data / "config.json").read_text())
        rows = sorted((json.loads(line) for f in data.glob("run-*.jsonl") for line in f.open()), key=lambda r: (r["run"], r["problem"]))
        for r in rows:
            folder = ROOT / "responses" / name / f"run-{r['run']}"
            folder.mkdir(parents=True, exist_ok=True)
            (folder / f"problem-{r['problem']:02}.txt").write_text(readable(r, title, config))
        (ROOT / "results" / f"{name}.md").write_text(table(name, title, rows))
    files = sorted(p for d in ("data", "prompts", "console-log") for p in (ROOT / d).rglob("*") if p.is_file())
    (ROOT / "SHA256SUMS").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(ROOT)}\n" for p in files))
    print(sum(1 for p in (ROOT / "responses").rglob("*.txt")), "responses,", len(files), "checksums")


if __name__ == "__main__":
    main()
