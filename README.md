# ParseFlow

> Robust structured output parsing for LLM responses

[![CI](https://github.com/MukundaKatta/ParseFlow/actions/workflows/ci.yml/badge.svg)](https://github.com/MukundaKatta/ParseFlow/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)]()

## What is ParseFlow?

ParseFlow is a Python library for parsing, validating, and transforming LLM text outputs into structured data. It handles messy, inconsistent model outputs and extracts clean JSON, tables, lists, and key-value pairs with robust error recovery including JSON repair.

## Features

- JSON extraction from messy LLM output (with repair for common issues)
- Markdown table parsing to structured data
- Code block extraction (any language)
- Key-value pair extraction
- List parsing (ordered, unordered, nested)
- Pydantic model validation of parsed output
- Composable parser pipeline

## Quick Start

```bash
pip install parseflow
```

```python
from parseflow import JsonParser, extract_json, repair_json

# Extract JSON from messy LLM output
text = """
Sure! Here's the data you requested:
```json
{"name": "Alice", "age": 30, "skills": ["Python", "ML"]}
```
Hope that helps!
"""

result = extract_json(text)
print(result)  # {"name": "Alice", "age": 30, "skills": ["Python", "ML"]}

# Repair broken JSON
broken = "{'name': 'Bob', age: 25, 'active': True,}"
fixed = repair_json(broken)
print(fixed)  # {"name": "Bob", "age": 25, "active": true}
```

## Architecture

```mermaid
graph TD
    A[Raw LLM Output] --> B[Parser Selection]
    B --> C[JsonParser]
    B --> D[MarkdownParser]
    B --> E[ListParser]
    B --> F[KeyValueParser]
    C --> G[JSON Repair]
    G --> H[Validation]
    D --> H
    E --> H
    F --> H
    H --> I[Structured Output]
```

## Tech Stack

- **Python 3.11+** - Modern Python with type hints
- **Pydantic** - Output validation and schema enforcement
- **re** - Regex-based extraction patterns

## Inspired By

This project was inspired by LLM structured output parsing needs (LangChain OutputParsers, Instructor) but takes a different approach by focusing on robust extraction and repair without requiring LLM-specific dependencies.

---

**Built by [Officethree Technologies](https://github.com/MukundaKatta)** | Made with love and AI
