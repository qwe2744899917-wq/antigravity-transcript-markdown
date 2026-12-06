#!/usr/bin/env python3
"""Render user prompts and assistant replies from an Antigravity transcript."""
import argparse
import json
import re
import sys
from pathlib import Path

ROLES = {
    "USER_INPUT": "User",
    "PLANNER_RESPONSE": "Antigravity",
}


def read_steps(source):
    steps = {}
    with source.open(encoding="utf-8-sig") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"Invalid JSON on line {line_number}: {error.msg}") from error
            if not isinstance(record, dict):
                raise ValueError(f"Expected a JSON object on line {line_number}")
            index = record.get("step_index")
            if type(index) is int and index >= 0:
                steps[index] = record
    return steps


def literal_block(text):
    fence = chr(96) * max(3, max(map(len, re.findall(chr(96) + "+", text)), default=0) + 1)
    return f"{fence}text\n{text}\n{fence}"


def render_transcript(steps):
    blocks = ["# Antigravity conversation"]
    for index, record in sorted(steps.items()):
        event_type = record.get("type")
        role = ROLES.get(event_type) if isinstance(event_type, str) else None
        message = record.get("content")
        if not role or not isinstance(message, str):
            continue
        message = message.strip()
        marker = "<USER_REQUEST>"
        if event_type == "USER_INPUT" and message.startswith(marker):
            message = message[len(marker):].split("</USER_REQUEST>", 1)[0].strip()
        if not message:
            continue
        blocks.append(f"## {role} · Step {index}")
        if "content" in (record.get("truncated_fields") or []):
            blocks.append("The source log marks this message as truncated.")
        blocks.append(literal_block(message))
    if len(blocks) == 1:
        raise ValueError("The transcript contains no user prompts or assistant replies.")
    return "\n\n".join(blocks) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("transcript", type=Path, help="A transcript.jsonl file")
    parser.add_argument("-o", "--output", type=Path, help="Create this Markdown file")
    args = parser.parse_args()
    try:
        rendered = render_transcript(read_steps(args.transcript))
        if args.output is None:
            sys.stdout.reconfigure(encoding="utf-8")
            sys.stdout.write(rendered)
        else:
            with args.output.open("x", encoding="utf-8", newline="\n") as output:
                output.write(rendered)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Export failed: {error}\n")


if __name__ == "__main__":
    main()
