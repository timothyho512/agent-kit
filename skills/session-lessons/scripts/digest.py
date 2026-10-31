#!/usr/bin/env python3
"""Condense a Claude Code or Codex session transcript (.jsonl) into a readable digest.

Usage: python3 -I digest.py <transcript.jsonl> [max_chars_per_message]

User messages are kept in full (up to the limit), assistant text is kept,
and each tool call becomes one line. Tool output is dropped.
"""
import json
import sys

LIMIT = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
NOISE = ("<system-reminder>", "<environment_context>", "<user_instructions>", "# AGENTS.md",
         "<recommended_plugins>", "<local-command-stdout>", "<local-command-caveat>")


def clip(text):
    text = text.strip()
    return text if len(text) <= LIMIT else text[:LIMIT] + " [...]"


def claude_turn(rec):
    kind = rec.get("type")
    if kind not in ("user", "assistant") or rec.get("isMeta"):
        return []
    content = rec.get("message", {}).get("content")
    if isinstance(content, str):
        return [(kind, content)]
    out = []
    for block in content or []:
        if block.get("type") == "text":
            out.append((kind, block.get("text", "")))
        elif block.get("type") == "tool_use":
            args = json.dumps(block.get("input", {}))[:160]
            out.append(("tool", f"{block.get('name')} {args}"))
    return out


def codex_turn(rec):
    payload = rec.get("payload", {})
    if rec.get("type") != "response_item":
        return []
    kind = payload.get("type")
    if kind == "message" and payload.get("role") in ("user", "assistant"):
        text = "".join(c.get("text", "") for c in payload.get("content", []))
        return [(payload["role"], text)]
    if kind in ("function_call", "custom_tool_call"):
        args = (payload.get("arguments") or payload.get("input") or "")[:160]
        return [("tool", f"{payload.get('name')} {args}")]
    return []


def main():
    path = sys.argv[1]
    turn = 0
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            parse = codex_turn if "payload" in rec else claude_turn
            for role, text in parse(rec):
                if not text.strip():
                    continue
                # Harness-injected context is noise for a review.
                head = text.lstrip()
                if role == "user" and head.startswith(NOISE):
                    continue
                if role == "user" and head.startswith("<command-") and "<command-args></command-args>" in head:
                    continue
                if role == "user":
                    turn += 1
                    print(f"\n### Turn {turn} - USER\n{clip(text)}")
                elif role == "assistant":
                    print(f"\n[agent] {clip(text)}")
                else:
                    print(f"  > tool: {text}")
    print(f"\n(Raw transcript: {path})")


if __name__ == "__main__":
    main()
