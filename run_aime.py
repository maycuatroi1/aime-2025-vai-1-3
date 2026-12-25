#!/usr/bin/env python3
"""Run AIME 2025 several times against an OpenAI-compatible API and record every response under data/<series>/.

The grading rules were fixed before the first run, see PROTOCOL.md. The API key is read from an environment variable.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import json
import os
import sys
import threading
import time
from pathlib import Path

import httpx

from regrade import last_boxed_integer

ROOT = Path(__file__).resolve().parent
PROBLEMS_URL = "https://datasets-server.huggingface.co/rows?dataset=MathArena%2Faime_2025&config=default&split=train&offset=0&length=30"
PROMPT = "{problem}\n\nPlease reason step by step, and put your final answer within \\boxed{{}}. The answer is an integer between 0 and 999 inclusive."
RETRY_STATUS = {408, 409, 429, 500, 502, 503, 504, 520, 522, 524}
MAX_ATTEMPTS = 6


def fetch_problems() -> list[dict]:
    items = [r["row"] for r in httpx.get(PROBLEMS_URL, timeout=60).raise_for_status().json()["rows"]]
    if len(items) != 30:
        sys.exit(f"Expected 30 problems, got {len(items)}")
    return items


def ask_whole(client: httpx.Client, url: str, body: dict) -> dict:
    started = time.monotonic()
    resp = client.post(url, json=body)
    if resp.status_code != 200:
        raise httpx.HTTPStatusError(f"{resp.status_code}: {resp.text[:300]}", request=resp.request, response=resp)
    data = resp.json()
    choice = data["choices"][0]
    message = choice["message"]
    return {"text": message.get("content") or "", "thinking": message.get("reasoning_content") or message.get("reasoning") or "",
            "finish": choice["finish_reason"], "usage": data["usage"], "models": [data.get("model")], "id": data.get("id"),
            "seconds": round(time.monotonic() - started, 1)}


def ask(client: httpx.Client, url: str, body: dict) -> dict:
    if not body["stream"]:
        return ask_whole(client, url, body)
    answer, thinking, models, finish, usage, request_id = [], [], [], None, {}, None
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
            request_id = chunk.get("id") or request_id
            if chunk.get("model") and chunk["model"] not in models:
                models.append(chunk["model"])
            for choice in chunk.get("choices") or []:
                delta = choice.get("delta") or {}
                answer.append(delta.get("content") or "")
                thinking.append(delta.get("reasoning_content") or delta.get("reasoning") or "")
                finish = choice.get("finish_reason") or finish
    if finish is None or not usage.get("completion_tokens"):
        received = sum(map(len, answer)) + sum(map(len, thinking))
        raise httpx.RemoteProtocolError(f"broken stream: finish={finish}, no usage, {received} characters received")
    return {"text": "".join(answer), "thinking": "".join(thinking), "finish": finish, "usage": usage,
            "models": models, "id": request_id, "seconds": round(time.monotonic() - started, 1)}


def request_body(config: dict, problem: str) -> dict:
    messages = [{"role": "user", "content": PROMPT.format(problem=problem)}]
    if config.get("system"):
        messages.insert(0, {"role": "system", "content": config["system"]})
    body = {"model": config["model"], "messages": messages, "temperature": config["temperature"],
            "max_tokens": config["max_tokens"], "stream": config.get("stream", True)}
    if config["top_p"] is not None:
        body["top_p"] = config["top_p"]
    if body["stream"]:
        body["stream_options"] = {"include_usage": True}
    if config.get("thinking"):
        body["chat_template_kwargs"] = {k: config["thinking"] == "on" for k in ("enable_thinking", "thinking")}
    if config.get("provider"):
        body |= {"provider": {"order": [config["provider"]], "allow_fallbacks": False}, "reasoning": {"enabled": True}}
    return body


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--series", required=True, help="folder name under the data directory, one per configuration")
    ap.add_argument("--base", default="https://viettelai.vn/model-as-a-service/v1")
    ap.add_argument("--model", default="VAI-1.3")
    ap.add_argument("--key-env", default="MODELHUB_KEY", help="environment variable holding the API key")
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--problems", type=int, nargs="*", help="only these problem numbers")
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--top-p", type=float, default=0.95)
    ap.add_argument("--omit-top-p", action="store_true", help="leave top_p to the API default")
    ap.add_argument("--max-tokens", type=int, default=128000)
    ap.add_argument("--thinking", choices=["on", "off"], help="send chat_template_kwargs.enable_thinking")
    ap.add_argument("--provider", help="pin one OpenRouter provider and enable reasoning there")
    ap.add_argument("--system", help="system prompt")
    ap.add_argument("--no-stream", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--data", type=Path, default=ROOT / "data")
    a = ap.parse_args()

    config = {"base": a.base, "model": a.model, "temperature": a.temperature, "top_p": None if a.omit_top_p else a.top_p,
              "max_tokens": a.max_tokens, "thinking": a.thinking}
    config |= {k: v for k, v in (("provider", a.provider), ("system", a.system)) if v}
    if a.no_stream:
        config["stream"] = False
    folder = a.data / a.series
    folder.mkdir(parents=True, exist_ok=True)
    config_file = folder / "config.json"
    if config_file.exists() and json.loads(config_file.read_text()) != config:
        sys.exit(f"{config_file} records a different configuration. Use a new --series name.")
    config_file.write_text(json.dumps(config, ensure_ascii=False, indent=1) + "\n")

    key = os.environ.get(a.key_env, "").strip() or sys.exit(f"Set {a.key_env} first")
    problems = [p for p in fetch_problems() if not a.problems or p["problem_idx"] in a.problems]
    done = {(r["run"], r["problem"]) for f in folder.glob("run-*.jsonl") for r in map(json.loads, f.open())}
    jobs = [(run, p) for run in range(1, a.runs + 1) for p in problems if (run, p["problem_idx"]) not in done]
    client = httpx.Client(headers={"Authorization": f"Bearer {key}"}, timeout=httpx.Timeout(60, read=1800))
    lock, stop = threading.Lock(), threading.Event()

    def append(name: str, row: dict) -> None:
        with lock, (folder / name).open("a") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    def work(job: tuple[int, dict]) -> str | None:
        run, p = job
        number, error = p["problem_idx"], ""
        for attempt in range(1, MAX_ATTEMPTS + 1):
            if stop.is_set():
                return None
            try:
                got = ask(client, f"{a.base}/chat/completions", request_body(config, p["problem"]))
                if len({name.split("/")[-1] for name in got["models"]}) == 1:
                    break
                error = f"answered by {got['models']}"
                append("answered-by-other-model.jsonl", {"run": run, "problem": number, "models_seen": got["models"], "id": got["id"],
                                                         "seconds": got["seconds"], "usage": got["usage"], "text": got["text"], "thinking": got["thinking"]})
            except httpx.HTTPStatusError as e:
                if e.response.status_code not in RETRY_STATUS:
                    stop.set()
                    return str(e)
                error = str(e)
            except httpx.TransportError as e:
                error = f"{type(e).__name__}: {e}"
            append("retries.jsonl", {"run": run, "problem": number, "attempt": attempt, "error": error,
                                     "at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
            time.sleep(min(120, 5 * 2 ** (attempt - 1)))
        else:
            return f"run {run} problem {number}: {error}"
        answer = last_boxed_integer(got["text"])
        row = {"run": run, "problem": number, "expected": p["answer"], "answer": answer, "correct": answer == p["answer"],
               "finish": got["finish"], "tokens_in": got["usage"].get("prompt_tokens", 0), "tokens_out": got["usage"].get("completion_tokens", 0),
               "seconds": got["seconds"], "model_reported": got["models"][-1], "models_seen": got["models"], "id": got["id"],
               "finished_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "text": got["text"], "thinking": got["thinking"]}
        append(f"run-{run}.jsonl", row)
        print(f"run {run} problem {number:2} {'right' if row['correct'] else 'WRONG'} {answer} / {p['answer']} "
              f"{row['finish']} {row['tokens_out']} tokens {row['seconds']}s", flush=True)
        return None

    with cf.ThreadPoolExecutor(a.workers) as pool:
        for error in pool.map(work, jobs):
            if error:
                print("ERROR", error, file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()
