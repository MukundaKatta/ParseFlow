"""Tests for ParseFlow parsers."""

from parseflow.core import (
    CodeBlockParser,
    JsonParser,
    KeyValueParser,
    ListParser,
    MarkdownTableParser,
)
from parseflow.utils import extract_json, repair_json, extract_code_blocks


class TestJsonParser:
    """Tests for JSON extraction and parsing."""

    def test_extract_json_from_code_block(self) -> None:
        text = '''Here is the data:
```json
{"name": "Alice", "age": 30}
```
'''
        parser = JsonParser()
        result = parser.parse(text)
        assert result.success
        assert result.data == {"name": "Alice", "age": 30}

    def test_extract_json_from_raw_text(self) -> None:
        text = 'The result is {"count": 42, "items": [1, 2, 3]} and more text.'
        parser = JsonParser()
        result = parser.parse(text)
        assert result.success
        assert result.data["count"] == 42
        assert result.data["items"] == [1, 2, 3]

    def test_repair_single_quotes(self) -> None:
        broken = "{'name': 'Bob', 'age': 25}"
        repaired = repair_json(broken)
        assert repaired is not None
        import json
        data = json.loads(repaired)
        assert data["name"] == "Bob"

    def test_repair_trailing_comma(self) -> None:
        broken = '{"a": 1, "b": 2,}'
        repaired = repair_json(broken)
        assert repaired is not None

    def test_repair_python_booleans(self) -> None:
        broken = '{"active": True, "deleted": False, "value": None}'
        repaired = repair_json(broken)
        assert repaired is not None
        import json
        data = json.loads(repaired)
        assert data["active"] is True
        assert data["deleted"] is False
        assert data["value"] is None

    def test_no_json_fails(self) -> None:
        parser = JsonParser()
        result = parser.parse("no json here at all")
        assert not result.success


class TestMarkdownTableParser:
    """Tests for markdown table parsing."""

    def test_parse_simple_table(self) -> None:
        text = """
| Name  | Age |
|-------|-----|
| Alice | 30  |
| Bob   | 25  |
"""
        parser = MarkdownTableParser()
        result = parser.parse(text)
        assert result.success
        assert len(result.data) == 2
        assert result.data[0]["Name"] == "Alice"
        assert result.data[1]["Age"] == "25"

    def test_no_table(self) -> None:
        parser = MarkdownTableParser()
        result = parser.parse("just some text")
        assert not result.success


class TestListParser:
    """Tests for list parsing."""

    def test_parse_unordered(self) -> None:
        text = "- item one\n- item two\n- item three"
        parser = ListParser()
        result = parser.parse(text)
        assert result.success
        assert len(result.data) == 3
        assert result.data[0] == "item one"

    def test_parse_ordered(self) -> None:
        text = "1. first\n2. second\n3. third"
        parser = ListParser()
        result = parser.parse(text)
        assert result.success
        assert len(result.data) == 3


class TestKeyValueParser:
    """Tests for key-value parsing."""

    def test_parse_colon_separated(self) -> None:
        text = "Name: Alice\nAge: 30\nCity: NYC"
        parser = KeyValueParser()
        result = parser.parse(text)
        assert result.success
        assert result.data["Name"] == "Alice"
        assert result.data["Age"] == "30"


class TestCodeBlockParser:
    """Tests for code block extraction."""

    def test_extract_python_block(self) -> None:
        text = '''Here is code:
```python
def hello():
    print("hi")
```
'''
        parser = CodeBlockParser(language="python")
        result = parser.parse(text)
        assert result.success
        assert "def hello" in result.data[0].content

    def test_extract_all_blocks(self) -> None:
        text = '''```python
x = 1
```

```javascript
const y = 2;
```'''
        blocks = extract_code_blocks(text)
        assert len(blocks) == 2
