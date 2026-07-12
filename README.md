# RegexLab

Interactive regex tester, explainer, and cheat sheet MCP server for developers, data analysts, and anyone who works with regular expressions.

## Tools

- `regex_test`: Test a regex pattern against a test string, returning matches and groups.
- `regex_explain`: Break down a regex pattern into explainable parts.
- `regex_cheatsheet`: Return a regex syntax cheat sheet.

## Installation

### Via Smithery (Recommended)

```bash
smithery install regexlab
```

### Manual Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/Rumblingb/regexlab.git
   cd regexlab
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the MCP server:
   ```bash
   python server.py
   ```

## Usage Examples

### Test a Regex Pattern

```json
{
  "name": "regex_test",
  "arguments": {
    "pattern": "\\b[A-Z][a-z]+\\b",
    "test_string": "Hello World, this is a Test.",
    "flags": ""
  }
}
```

**Response:**
```json
{
  "result": {
    "pattern": "\\b[A-Z][a-z]+\\b",
    "flags": "none",
    "test_string": "Hello World, this is a Test.",
    "matches": [
      { "match": "Hello", "start": 0, "end": 5, "groups": [] },
      { "match": "World", "start": 6, "end": 11, "groups": [] },
      { "match": "Test", "start": 24, "end": 28, "groups": [] }
    ],
    "match_count": 3
  }
}
```

### Explain a Regex Pattern

```json
{
  "name": "regex_explain",
  "arguments": {
    "pattern": "\\d{3}-\\d{2}-\\d{4}"
  }
}
```

**Response:**
```json
{
  "result": {
    "pattern": "\\d{3}-\\d{2}-\\d{4}",
    "explanation": [
      "Escape character: \\d matches digit (0-9)",
      "{3} matches exactly 3 times (simplified)",
      "Literal character: '-'",
      "Escape character: \\d matches digit (0-9)",
      "{2} matches exactly 2 times (simplified)",
      "Literal character: '-'",
      "Escape character: \\d matches digit (0-9)",
      "{4} matches exactly 4 times (simplified)"
    ]
  }
}
```

### Get Regex Cheat Sheet

```json
{
  "name": "regex_cheatsheet",
  "arguments": {}
}
```

**Response:**
```json
{
  "result": {
    "character_classes": {
      ".": "Any character except newline",
      "\\d": "Digit (0-9)",
      "\\D": "Non-digit",
      "\\w": "Word character (a-z, A-Z, 0-9,_)",
      "\\W": "Non-word character",
      "\\s": "Whitespace (space, tab, newline)",
      "\\S": "Non-whitespace",
      "[abc]": "Any of a, b, c",
      "[^abc]": "Any character except a, b, c",
      "[a-z]": "Any lowercase letter",
      "[A-Z]": "Any uppercase letter",
      "[0-9]": "Any digit"
    },
    "quantifiers": {
      "*": "Zero or more",
      "+": "One or more",
      "?": "Zero or one",
      "{n}": "Exactly n times",
      "{n,}": "At least n times",
      "{n,m}": "Between n and m times"
    },
    "anchors": {
      "^": "Start of string",
      "$": "End of string",
      "\\b": "Word boundary",
      "\\B": "Not a word boundary"
    },
    "groups": {
      "(...)": "Capturing group",
      "(?:...)": "Non-capturing group",
      "(?=...)": "Positive lookahead",
      "(?!...)": "Negative lookahead",
      "(?<=...)": "Positive lookbehind",
      "(?<!...)": "Negative lookbehind"
    },
    "flags": {
      "i": "Case-insensitive",
      "m": "Multi-line (^ and $ match start/end of each line)",
      "s": "Dot-all (dot matches newline)",
      "x": "Verbose (ignore whitespace and allow comments)"
    }
  }
}
```

## Pricing

- **Free Tier**: 50 requests per month (rate-limited)
- **Pro Tier**: $7/month for unlimited requests

Get your Pro key at: [https://buy.stripe.com/your-link-here](https://buy.stripe.com/your-link-here)

Use the Pro key by setting the environment variable `PRO_KEY` or via the Smithery configuration.

## License

MIT License - see the [LICENSE](LICENSE) file for details.

## About AgentPay Labs

RegexLab is part of the AgentPay Labs suite of Micro-SaaS MCP servers designed to help developers ship faster.

Built by Rajiv "Roshi" Baskaran.