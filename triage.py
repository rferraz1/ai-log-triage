#!/usr/bin/env python3
"""
Reads a log file (build/CI/application) and uses the Claude API to
triage it: likely cause, severity, and suggested fix.
"""
import argparse
import os
import sys

import anthropic

MODEL = "claude-sonnet-5"

SYSTEM_PROMPT = """You are a senior DevOps engineer triaging an error log.

Given a log excerpt (build, CI/CD, or production application), respond in English, in markdown, with exactly this structure:

## Likely cause
(1-3 sentences, straight to the point)

## Severity
(Low / Medium / High / Critical, with one line justifying it)

## Suggested fix
(concrete, actionable steps, not generic advice)

## Confidence
(High / Medium / Low - how much information the log has to be confident about the diagnosis)

If the log doesn't have enough information to diagnose confidently, say so explicitly in the Confidence section and list what additional information would help."""


def triage_log(log_text: str) -> str:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Error: ANTHROPIC_API_KEY environment variable not found.", file=sys.stderr)
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)

    response = client.messages.create(
        model=MODEL,
        max_tokens=800,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"Log:\n\n```\n{log_text}\n```"}],
    )

    text_blocks = [block.text for block in response.content if block.type == "text"]
    return "\n".join(text_blocks)


def main():
    parser = argparse.ArgumentParser(description="AI-powered error log triage (Claude).")
    parser.add_argument("log_path", help="Path to the log file to analyze")
    args = parser.parse_args()

    if not os.path.isfile(args.log_path):
        print(f"File not found: {args.log_path}", file=sys.stderr)
        sys.exit(1)

    with open(args.log_path, "r", encoding="utf-8", errors="ignore") as f:
        log_text = f.read()

    print(f"Analyzing '{args.log_path}' ({len(log_text)} characters)...\n", file=sys.stderr)
    diagnosis = triage_log(log_text)
    print(diagnosis)


if __name__ == "__main__":
    main()
