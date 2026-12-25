#!/usr/bin/env python3
"""Chạy AIME 2025 nhiều lượt trên một model kiểu OpenAI API rồi tính độ dao động giữa các lượt.

Cách chấm chốt trước khi chạy nằm trong aime-giao-thuc.md. Khoá đọc từ biến MODELHUB_KEY hoặc `evo cred`.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import json
import math
import os
import re
import statistics as st
import subprocess
import sys
import threading
import time
from pathlib import Path

import httpx

ROWS_URL = "https://datasets-server.huggingface.co/rows?dataset=MathArena%2Faime_2025&config=default&split=train&offset=0&length=30"
PROMPT = "{problem}\n\nPlease reason step by step, and put your final answer within \\boxed{{}}. The answer is an integer between 0 and 999 inclusive."
CREDITS_PER_MTOK = {"in": 1800, "out": 3550}
RAW_DIR = Path.home() / ".evo/brand/omelet-blog/lab/vai-1-3-aime"
RETRY_STATUS = {408, 409, 429, 500, 502, 503, 504, 520, 522, 524}


def api_key(cred: str) -> str:
    if key := os.environ.get("MODELHUB_KEY"):
        return key.strip()
    done = subprocess.run(["evo", "cred", "get", cred], capture_output=True, text=True)
    if done.returncode or not done.stdout.strip():
        sys.exit(f"Chưa có khoá {cred}. Copy khoá rồi chạy: pbpaste | evo cred add {cred} --from-stdin")
    return done.stdout.strip()


def problems(cache: Path) -> list[dict]:
    if not cache.exists():
        rows = httpx.get(ROWS_URL, timeout=60).raise_for_status().json()["rows"]
        cache.write_text(json.dumps([r["row"] for r in rows], ensure_ascii=False))
    items = json.loads(cache.read_text())
    if len(items) != 30:
        sys.exit(f"Bộ đề có {len(items)} câu, cần 30")
    return items


def boxed(text: str) -> int | None:
    found = re.findall(r"\\boxed\s*\{((?:[^{}]|\{[^{}]*\})*)\}", text)
    if not found:
        return None
    inner = re.sub(r"\\(?:text|mathrm|mathbf)\s*\{([^{}]*)\}", r"\1", found[-1])
    digits = re.sub(r"[\s,$]|\\[,;!]", "", inner)
    return int(digits) if re.fullmatch(r"\d{1,4}", digits) else None


def ask(client: httpx.Client, url: str, body: dict) -> dict:
    answer, thinking, finish, usage, model, reply_id = [], [], None, {}, None, None
    started = time.monotonic()
    with client.stream("POST", url, json=body) as resp:
        if resp.status_code != 200:
            detail = resp.read().decode("utf-8", "replace")[:300]
            raise httpx.HTTPStatusError(f"{resp.status_code}: {detail}", request=resp.request, response=resp)
        for line in resp.iter_lines():
            if not line.startswith("data:") or line.strip() == "data: [DONE]":
                continue
            chunk = json.loads(line[5:])
            if "error" in chunk:
                raise httpx.RemoteProtocolError(str(chunk["error"])[:300])
            usage = chunk.get("usage") or usage
            reply_id = chunk.get("id") or reply_id
            model = chunk.get("model") or model
            for choice in chunk.get("choices") or []:
                delta = choice.get("delta") or {}
                answer.append(delta.get("content") or "")
                thinking.append(delta.get("reasoning_content") or delta.get("reasoning") or "")
                finish = choice.get("finish_reason") or finish
    if finish is None or not usage.get("completion_tokens"):
        got = sum(map(len, answer)) + sum(map(len, thinking))
        raise httpx.RemoteProtocolError(f"stream đứt: finish={finish}, không có usage, đã nhận {got} ký tự")
    return {"text": "".join(answer), "thinking": "".join(thinking), "finish": finish, "usage": usage,
            "model": model, "id": reply_id, "seconds": round(time.monotonic() - started, 1)}


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / d
    return mid - half, mid + half


def credits(rows: list[dict]) -> float:
    return sum(r["in"] * CREDITS_PER_MTOK["in"] + r["out"] * CREDITS_PER_MTOK["out"] for r in rows) / 1e6


def summary(rows: list[dict], runs: int, size: int) -> dict:
    by_run = {r: [x for x in rows if x["run"] == r] for r in range(1, runs + 1)}
    full = {r: xs for r, xs in by_run.items() if len(xs) == size}
    scores = [sum(x["dung"] for x in xs) for xs in full.values()]
    graded = [x for xs in full.values() for x in xs]
    per_item = {i: sum(x["dung"] for x in graded if x["cau"] == i) for i in sorted({x["cau"] for x in graded})}
    out = {"luot_du": len(full), "so_cau": size, "dung_moi_luot": scores, "credit": round(credits(rows)),
           "het_token": sum(x["finish"] == "length" for x in graded),
           "khong_co_boxed": sum(x["tra_loi"] is None for x in graded), "dung_theo_cau": per_item}
    if scores:
        pct = [100 * s / size for s in scores]
        lo, hi = wilson(sum(scores), size * len(scores))
        out |= {"trung_binh": round(st.mean(pct), 2), "thap_nhat": round(min(pct), 2), "cao_nhat": round(max(pct), 2),
                "do_lech_chuan": round(st.stdev(pct), 2) if len(pct) > 1 else None,
                "wilson95_gop": [round(100 * lo, 2), round(100 * hi, 2)],
                "token_ra_trung_vi": round(st.median(x["out"] for x in graded))}
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base", default="https://viettelai.vn/model-as-a-service/v1")
    ap.add_argument("--model", default="VAI-1.3")
    ap.add_argument("--cred", default="viettel_modelhub.api_key")
    ap.add_argument("--ten", required=True, help="tên cấu hình, dùng đặt tên file")
    ap.add_argument("--luot", type=int, default=10)
    ap.add_argument("--cau", type=int, nargs="*", help="chỉ chạy các câu này (chạy thử)")
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--top-p", type=float, default=0.95)
    ap.add_argument("--max-tokens", type=int, default=128000)
    ap.add_argument("--thinking", choices=["on", "off"], help="gửi chat_template_kwargs.enable_thinking")
    ap.add_argument("--provider", help="ghim một nhà cung cấp trên OpenRouter, bật suy luận theo tham số của OpenRouter")
    ap.add_argument("--song-song", type=int, default=4)
    ap.add_argument("--tran-credit", type=float, default=45000)
    ap.add_argument("--raw", type=Path, default=RAW_DIR)
    ap.add_argument("--chi-tinh", action="store_true", help="không gọi API, chỉ tính lại từ file đã có")
    ap.add_argument("--gia", type=float, nargs=2, default=[1800, 3550], metavar=("VAO", "RA"), help="credit cho 1 triệu token")
    a = ap.parse_args()
    CREDITS_PER_MTOK.update({"in": a.gia[0], "out": a.gia[1]})

    a.raw.mkdir(parents=True, exist_ok=True)
    items = problems(a.raw / "aime_2025.json")
    if a.cau:
        items = [p for p in items if p["problem_idx"] in a.cau]
    log = a.raw / f"{a.ten}.jsonl"
    broken = a.raw / f"{a.ten}.goi-lai.jsonl"
    rows = [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
    config = {k: getattr(a, k) for k in ("base", "model", "temperature", "top_p", "max_tokens", "thinking")}
    if a.provider:
        config["provider"] = a.provider
    config_file = a.raw / f"{a.ten}.config.json"
    if config_file.exists() and json.loads(config_file.read_text()) != config:
        sys.exit(f"{config_file} ghi cấu hình khác. Đổi cấu hình thì đặt --ten mới, không trộn hai cấu hình vào một file")

    if not a.chi_tinh:
        config_file.write_text(json.dumps(config, ensure_ascii=False, indent=1))
        client = httpx.Client(headers={"Authorization": f"Bearer {api_key(a.cred)}"}, timeout=httpx.Timeout(60, read=600))
        lock, stop = threading.Lock(), threading.Event()
        done = {(r["run"], r["cau"]) for r in rows}
        jobs = [(r, p) for r in range(1, a.luot + 1) for p in items if (r, p["problem_idx"]) not in done]

        def work(job: tuple[int, dict]) -> str | None:
            run, p = job
            body = {"model": a.model, "messages": [{"role": "user", "content": PROMPT.format(problem=p["problem"])}],
                    "temperature": a.temperature, "top_p": a.top_p, "max_tokens": a.max_tokens,
                    "stream": True, "stream_options": {"include_usage": True}}
            if a.thinking:
                body["chat_template_kwargs"] = {k: a.thinking == "on" for k in ("enable_thinking", "thinking")}
            if a.provider:
                body |= {"provider": {"order": [a.provider], "allow_fallbacks": False}, "reasoning": {"enabled": True}}
            for attempt in range(6):
                if stop.is_set():
                    return None
                try:
                    got = ask(client, f"{a.base}/chat/completions", body)
                    break
                except httpx.HTTPStatusError as e:
                    if e.response.status_code not in RETRY_STATUS:
                        stop.set()
                        return str(e)
                    error = str(e)
                except httpx.TransportError as e:
                    error = f"{type(e).__name__}: {e}"
                with lock, broken.open("a") as f:
                    f.write(json.dumps({"run": run, "cau": p["problem_idx"], "lan": attempt + 1, "loi": error,
                                        "luc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}, ensure_ascii=False) + "\n")
                time.sleep(min(120, 5 * 2 ** attempt))
            else:
                return f"lượt {run} câu {p['problem_idx']}: {error}"
            reply = boxed(got["text"])
            row = {"run": run, "cau": p["problem_idx"], "dap_an": p["answer"], "tra_loi": reply,
                   "dung": reply == p["answer"], "finish": got["finish"], "in": got["usage"].get("prompt_tokens", 0),
                   "out": got["usage"].get("completion_tokens", 0), "giay": got["seconds"], "model_tra_ve": got["model"], "id": got["id"],
                   "luc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                   "text": got["text"], "thinking": got["thinking"]}
            with lock:
                rows.append(row)
                with log.open("a") as f:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
                spent = credits(rows)
                print(f"lượt {run:2} câu {row['cau']:2} {'đúng' if row['dung'] else 'SAI '} {reply} / {p['answer']} "
                      f"{row['finish']} {row['out']} token {row['giay']}s, đã dùng {spent:.0f} credit", flush=True)
                if spent > a.tran_credit:
                    stop.set()
            return None

        with cf.ThreadPoolExecutor(a.song_song) as pool:
            for error in pool.map(work, jobs):
                if error:
                    print("LỖI", error, file=sys.stderr, flush=True)

    result = {"cau_hinh": config, "ket_qua": summary(rows, a.luot, len(items))}
    result["ket_qua"]["so_lan_goi_lai"] = len(broken.read_text().splitlines()) if broken.exists() else 0
    print(json.dumps(result, ensure_ascii=False, indent=1))
    if not a.cau:
        slim = [{k: v for k, v in r.items() if k not in ("text", "thinking")} for r in rows]
        out = Path(__file__).resolve().parent / f"aime-{a.ten}.json"
        out.write_text(json.dumps(result | {"tung_cau": sorted(slim, key=lambda r: (r["run"], r["cau"]))}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
