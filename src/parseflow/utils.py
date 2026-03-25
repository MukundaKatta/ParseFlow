"""Utility functions for text extraction, JSON repair, and parsing helpers."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any


@dataclass
class CodeBlock:
    """A parsed code block with language and content."""

    language: str
    content: str


def extract_json(text: str) -> Any | None:
    """Extract the first valid JSON object or array from text.

    Looks for JSON in code blocks first, then tries to find raw JSON.
    """
    # Try code blocks first
    code_block_pattern = re.compile(
        r"```(?:json)?\s*\n(.*?)\n\s*```", re.DOTALL
    )
    for match in code_block_pattern.finditer(text):
        try:
            return json.loads(match.group(1).strip())
        except json.JSONDecodeError:
            continue

    # Try to find raw JSON objects or arrays
    for start_char, end_char in [("{", "}"), ("[", "]")]:
        start = text.find(start_char)
        if start == -1:
            continue

        depth = 0
        in_string = False
        escape_next = False

        for i in range(start, len(text)):
            c = text[i]
            if escape_next:
                escape_next = False
                continue
            if c == "\\":
                escape_next = True
                continue
            if c == '"' and not escape_next:
                in_string = not in_string
                continue
            if in_string:
                continue
            if c == start_char:
                depth += 1
            elif c == end_char:
                depth -= 1
                if depth == 0:
                    candidate = text[start : i + 1]
                    try:
                        return json.loads(candidate)
                    except json.JSONDecodeError:
                        break

    return None


def repair_json(text: str) -> str | None:
    """Attempt to repair common JSON issues in text.

    Handles: single quotes, trailing commas, unquoted keys,
    Python booleans (True/False/None), missing quotes around values.
    """
    # Extract just the JSON-like portion
    start = -1
    for i, c in enumerate(text):
        if c in ("{", "["):
            start = i
            break

    if start == -1:
        return None

    end_char = "}" if text[start] == "{" else "]"
    end = text.rfind(end_char)
    if end == -1:
        return None

    candidate = text[start : end + 1]

    # Replace single quotes with double quotes (careful with apostrophes)
    result = _replace_single_quotes(candidate)

    # Fix Python booleans and None
    result = re.sub(r"\bTrue\b", "true", result)
    result = re.sub(r"\bFalse\b", "false", result)
    result = re.sub(r"\bNone\b", "null", result)

    # Remove trailing commas before } or ]
    result = re.sub(r",\s*([}\]])", r"\1", result)

    # Quote unquoted keys: {key: value} -> {"key": value}
    result = re.sub(
        r"(?<=[{,])\s*([a-zA-Z_]\w*)\s*:", r' "\1":', result
    )

    try:
        json.loads(result)
        return result
    except json.JSONDecodeError:
        return None


def _replace_single_quotes(text: str) -> str:
    """Replace single-quoted strings with double-quoted strings."""
    result = []
    i = 0
    while i < len(text):
        if text[i] == "'":
            # Check if this looks like a JSON string delimiter
            j = i + 1
            while j < len(text) and text[j] != "'":
                if text[j] == "\\":
                    j += 1
                j += 1
            if j < len(text):
                inner = text[i + 1 : j].replace('"', '\\"')
                result.append(f'"{inner}"')
                i = j + 1
                continue
        result.append(text[i])
        i += 1
    return "".join(result)


def extract_code_blocks(
    text: str, *, language: str | None = None
) -> list[CodeBlock]:
    """Extract fenced code blocks from markdown text."""
    pattern = re.compile(r"```(\w*)\s*\n(.*?)\n\s*```", re.DOTALL)
    blocks: list[CodeBlock] = []

    for match in pattern.finditer(text):
        lang = match.group(1).lower() or "text"
        content = match.group(2).strip()

        if language is None or lang == language.lower():
            blocks.append(CodeBlock(language=lang, content=content))

    return blocks


def extract_between(text: str, start_marker: str, end_marker: str) -> str | None:
    """Extract text between two markers."""
    start = text.find(start_marker)
    if start == -1:
        return None
    start += len(start_marker)
    end = text.find(end_marker, start)
    if end == -1:
        return None
    return text[start:end].strip()
