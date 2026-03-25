# ParseFlow Architecture

## Overview

ParseFlow uses a modular parser architecture where each parser specializes in extracting one type of structured data from raw text.

## Components

- **JsonParser** - Extracts JSON with automatic repair for common LLM output issues
- **MarkdownTableParser** - Converts markdown tables to list-of-dicts
- **ListParser** - Extracts ordered and unordered lists
- **KeyValueParser** - Extracts key-value pairs with configurable separators
- **CodeBlockParser** - Extracts fenced code blocks by language

## Data Flow

```
Raw Text -> Parser.parse() -> ParseResult(success, data, errors)
                                    |
                            ParseResult.unwrap() -> structured data or ValueError
```

## Design Principles

1. **Fail gracefully** - Always return a ParseResult, never raise on bad input
2. **Repair over reject** - Try to fix common issues before giving up
3. **No LLM dependency** - All parsing is deterministic, no API calls needed
