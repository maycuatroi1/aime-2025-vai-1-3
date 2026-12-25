#!/usr/bin/env python3
"""Rebuild the request LiteLLM sends when a stream breaks and falls back, then count its tokens with the Qwen3-32B tokenizer.

Two VAI-1.3 calls were logged by the vendor as "Qwen3 32B". Matching token counts show how that happened.
Needs: pip install tokenizers jinja2
"""
import json
import urllib.request
from pathlib import Path

import jinja2
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parent
QWEN = "https://huggingface.co/Qwen/Qwen3-32B-FP8/resolve/main/"
PROBLEMS_URL = "https://datasets-server.huggingface.co/rows?dataset=MathArena%2Faime_2025&config=default&split=train&offset=0&length=30"
# https://github.com/BerriAI/litellm/blob/v1.81.0-stable/litellm/router.py#L1425-L1436
CONTINUATION = (
    "You are a helpful assistant. You are given a message and you need to respond to it. You are also given a generated content. "
    "You need to respond to the message in continuation of the generated content. Do not repeat the same content. "
    "Your response should be in continuation of this text: "
)


def fetch(url):
    return urllib.request.urlopen(url, timeout=60).read().decode()


def main():
    tokenizer = Tokenizer.from_str(fetch(QWEN + "tokenizer.json"))
    config = json.loads(fetch(QWEN + "tokenizer_config.json"))
    chat = jinja2.Environment(trim_blocks=True, lstrip_blocks=True).from_string(config["chat_template"])
    problems = {r["row"]["problem_idx"]: r["row"]["problem"] for r in json.loads(fetch(PROBLEMS_URL))["rows"]}
    template = json.loads((ROOT / "prompts/prompts.json").read_text())["template"]
    rows = [json.loads(line) for line in (ROOT / "data/vai-1.3-vendor-settings/run-1.jsonl").open()]
    written_by_vai = next(r["text"] for r in rows if r["problem"] == 9)

    def tokens(problem, partial_answer, system=None):
        messages = [{"role": "system", "content": system}] if system else []
        messages += [{"role": "user", "content": template.format(problem=problems[problem])},
                     {"role": "system", "content": CONTINUATION}, {"role": "assistant", "content": partial_answer}]
        return len(tokenizer.encode(chat.render(messages=messages, add_generation_prompt=True), add_special_tokens=False).ids)

    checks = [("chatcmpl-5d27eca6, problem 9 after VAI-1.3 had written part of its answer", tokens(9, written_by_vai, "You are a helpful assistant."), 39567),
              ("chatcmpl-a553028b, problem 10 before any answer text", tokens(10, ""), 407)]
    for name, rebuilt, logged in checks:
        print(f"{name}: rebuilt {rebuilt}, vendor log {logged}, {'match' if rebuilt == logged else 'DIFFERENT'}")


if __name__ == "__main__":
    main()
