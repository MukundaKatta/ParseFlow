"""Core parsers for extracting structured data from LLM output."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any

from parseflow.utils import extract_json, repair_json, extract_code_blocks


@dataclass
class ParseResult:
    """Result of a parsing operation."""

    success: bool
    data: Any = None
    errors: list[str] = field(default_factory=list)
    raw_text: str = ""
    parser_name: str = ""

    def unwrap(self) -> Any:
        """Return data or raise ValueError if parsing failed."""
        if not self.success:
            raise ValueError(f"Parse failed: {'; '.join(self.errors)}")
        return self.data


class JsonParser:
    """Extract and parse JSON from text, with automatic repair."""

    def __init__(self, *, strict: bool = False) -> None:
        self.strict = strict

    def parse(self, text: str) -> ParseResult:
        """Extract JSON from text, attempting repair if needed."""
        extracted = extract_json(text)
        if extracted is not None:
            return ParseResult(
                success=True, data=extracted, raw_text=text, parser_name="JsonParser"
            )

        if self.strict:
            return ParseResult(
                success=False,
                errors=["No valid JSON found in text"],
                raw_text=text,
                parser_name="JsonParser",
            )

        # Try repair
        repaired = repair_json(text)
        if repaired is not None:
            try:
                data = json.loads(repaired)
                return ParseResult(
                    success=True, data=data, raw_text=text, parser_name="JsonParser"
                )
            except json.JSONDecodeError:
                pass

        return ParseResult(
            success=False,
            errors=["Could not extract or repair JSON from text"],
            raw_text=text,
            parser_name="JsonParser",
        )


class MarkdownTableParser:
    """Parse markdown tables into list of dictionaries."""

    def parse(self, text: str) -> ParseResult:
        """Extract and parse markdown tables from text."""
        tables: list[list[dict[str, str]]] = []
        lines = text.strip().split("\n")
        i = 0

        while i < len(lines):
            line = lines[i].strip()
            if "|" in line and i + 1 < len(lines):
                header_line = line
                sep_line = lines[i + 1].strip() if i + 1 < len(lines) else ""

                if re.match(r"^\|?[\s\-:|]+\|", sep_line):
                    headers = [
                        h.strip() for h in header_line.split("|") if h.strip()
                    ]
                    rows: list[dict[str, str]] = []
                    j = i + 2

                    while j < len(lines) and "|" in lines[j]:
                        cells = [
                            c.strip() for c in lines[j].split("|") if c.strip()
                        ]
                        if cells:
                            row = {}
                            for k, header in enumerate(headers):
                                row[header] = cells[k] if k < len(cells) else ""
                            rows.append(row)
                        j += 1

                    if rows:
                        tables.append(rows)
                    i = j
                    continue
            i += 1

        if not tables:
            return ParseResult(
                success=False,
                errors=["No markdown tables found"],
                raw_text=text,
                parser_name="MarkdownTableParser",
            )

        data = tables[0] if len(tables) == 1 else tables
        return ParseResult(
            success=True, data=data, raw_text=text, parser_name="MarkdownTableParser"
        )


class ListParser:
    """Parse ordered and unordered lists from text."""

    def parse(self, text: str) -> ParseResult:
        """Extract list items from text."""
        items: list[str] = []
        pattern = re.compile(
            r"^\s*(?:[-*+]|\d+[.)]\s)\s*(.*)", re.MULTILINE
        )

        for match in pattern.finditer(text):
            item = match.group(1).strip()
            if item:
                items.append(item)

        if not items:
            return ParseResult(
                success=False,
                errors=["No list items found"],
                raw_text=text,
                parser_name="ListParser",
            )

        return ParseResult(
            success=True, data=items, raw_text=text, parser_name="ListParser"
        )


class KeyValueParser:
    """Parse key-value pairs from text."""

    def __init__(self, separators: tuple[str, ...] = (":", "=", "->")) -> None:
        self.separators = separators

    def parse(self, text: str) -> ParseResult:
        """Extract key-value pairs from text."""
        pairs: dict[str, str] = {}
        sep_pattern = "|".join(re.escape(s) for s in self.separators)
        pattern = re.compile(
            rf"^\s*([A-Za-z_][\w\s]*?)\s*(?:{sep_pattern})\s*(.+)", re.MULTILINE
        )

        for match in pattern.finditer(text):
            key = match.group(1).strip()
            value = match.group(2).strip()
            if key and value:
                pairs[key] = value

        if not pairs:
            return ParseResult(
                success=False,
                errors=["No key-value pairs found"],
                raw_text=text,
                parser_name="KeyValueParser",
            )

        return ParseResult(
            success=True, data=pairs, raw_text=text, parser_name="KeyValueParser"
        )


class CodeBlockParser:
    """Extract code blocks from markdown-formatted text."""

    def __init__(self, language: str | None = None) -> None:
        self.language = language

    def parse(self, text: str) -> ParseResult:
        """Extract code blocks, optionally filtered by language."""
        blocks = extract_code_blocks(text, language=self.language)

        if not blocks:
            return ParseResult(
                success=False,
                errors=[f"No code blocks found{f' for language {self.language}' if self.language else ''}"],
                raw_text=text,
                parser_name="CodeBlockParser",
            )

        return ParseResult(
            success=True, data=blocks, raw_text=text, parser_name="CodeBlockParser"
        )
