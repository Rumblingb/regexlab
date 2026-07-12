#!/usr/bin/env python3
"""
RegexLab — Interactive regex tester, explainer, cheat sheet MCP server.

Tools:
- regex_test: Test a regex pattern against a test string, returning matches and groups.
- regex_explain: Break down a regex pattern into explainable parts.
- regex_cheatsheet: Return a regex syntax cheat sheet.
"""

import asyncio
import json
import re
import sys
from typing import Any, Dict
from collections import defaultdict

# ──────────────────────────── Configuration ────────────────────────────
RATE_LIMIT_FREE = 50
PRO_KEY = "PROL_AGENTPAY_DEMO"
USAGE_COUNTER: dict[str, int] = defaultdict(int)
PRO_USERS: set[str] = set()


def check_rate_limit(client_id: str | None) -> str | None:
    """Return error message if rate-limited, None otherwise."""
    if client_id and client_id in PRO_USERS:
        return None
    cid = client_id or "anonymous"
    if USAGE_COUNTER[cid] >= RATE_LIMIT_FREE:
        return f"Free tier limit of {RATE_LIMIT_FREE} calls reached. Upgrade at https://buy.stripe.com/your-link-here"
    USAGE_COUNTER[cid] += 1
    return None


# ──────────────────────── Tool Implementations ─────────────────────────


async def handle_regex_test(args: dict) -> dict:
    """Test a regex pattern against a test string."""
    pattern = args.get("pattern", "")
    test_string = args.get("test_string", "")
    flags_str = args.get("flags", "")
    if not pattern or not test_string:
        return {"error": "Missing required parameters: pattern, test_string"}

    # Parse flags
    flags = 0
    flag_map = {
        "i": re.IGNORECASE,
        "m": re.MULTILINE,
        "s": re.DOTALL,
        "x": re.VERBOSE,
    }
    for f in flags_str:
        if f in flag_map:
            flags |= flag_map[f]

    try:
        regex = re.compile(pattern, flags)
    except re.error as e:
        return {"error": f"Invalid regex pattern: {e}"}

    matches = []
    for m in regex.finditer(test_string):
        groups = m.groups()
        matches.append(
            {
                "match": m.group(0),
                "start": m.start(),
                "end": m.end(),
                "groups": list(groups) if groups else [],
            }
        )

    return {
        "result": {
            "pattern": pattern,
            "flags": flags_str or "none",
            "test_string": test_string,
            "matches": matches,
            "match_count": len(matches),
        }
    }


async def handle_regex_explain(args: dict) -> dict:
    """Provide a simple explanation of regex pattern components."""
    pattern = args.get("pattern", "")
    if not pattern:
        return {"error": "Missing required parameter: pattern"}

    # Very basic explanation: just break into literal and special chars
    # For a real implementation, you could use regexparse or similar.
    # We'll do a simple tokenization.
    explanation = []
    i = 0
    while i < len(pattern):
        c = pattern[i]
        if c == "\\":
            if i + 1 < len(pattern):
                nxt = pattern[i + 1]
                explanation.append(f"Escape character: \\{nxt} matches literal '{nxt}'")
                i += 2
            else:
                explanation.append("Escape character at end of pattern")
                i += 1
        elif c == ".":
            explanation.append(". matches any character except newline")
            i += 1
        elif c == "^":
            explanation.append("^ matches start of string")
            i += 1
        elif c == "$":
            explanation.append("$ matches end of string")
            i += 1
        elif c == "*":
            explanation.append("* matches zero or more of preceding element")
            i += 1
        elif c == "+":
            explanation.append("+ matches one or more of preceding element")
            i += 1
        elif c == "?":
            explanation.append("? matches zero or one of preceding element")
            i += 1
        elif c == "{":
            # simple quantifier {m,n}
            j = i + 1
            while j < len(pattern) and pattern[j] != "}":
                j += 1
            if j < len(pattern):
                quant = pattern[i : j + 1]
                explanation.append(f"{quant} matches exactly {quant} times (simplified)")
                i = j + 1
            else:
                explanation.append("{ (unmatched)")
                i += 1
        elif c == "[":
            # character class
            j = i + 1
            while j < len(pattern) and pattern[j] != "]":
                j += 1
            if j < len(pattern):
                cls = pattern[i : j + 1]
                explanation.append(f"[{cls}] matches any one character from the set")
                i = j + 1
            else:
                explanation.append("[ (unmatched)")
                i += 1
        elif c == "(":
            explanation.append("( starts a capturing group")
            i += 1
        elif c == ")":
            explanation.append(") ends a capturing group")
            i += 1
        elif c == "|":
            explanation.append("| acts as OR between left and right expressions")
            i += 1
        else:
            # literal character
            explanation.append(f"Literal character: '{c}'")
            i += 1

    return {"result": {"pattern": pattern, "explanation": explanation}}


async def handle_regex_cheatsheet(args: dict) -> dict:
    """Return a regex syntax cheat sheet."""
    cheatsheet = {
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
            "[0-9]": "Any digit",
        },
        "quantifiers": {
            "*": "Zero or more",
            "+": "One or more",
            "?": "Zero or one",
            "{n}": "Exactly n times",
            "{n,}": "At least n times",
            "{n,m}": "Between n and m times",
        },
        "anchors": {
            "^": "Start of string",
            "$": "End of string",
            "\\b": "Word boundary",
            "\\B": "Not a word boundary",
        },
        "groups": {
            "(...)": "Capturing group",
            "(?:...)": "Non-capturing group",
            "(?=...)": "Positive lookahead",
            "(?!...)": "Negative lookahead",
            "(?<=...)": "Positive lookbehind",
            "(?<!...)": "Negative lookbehind",
        },
        "flags": {
            "i": "Case-insensitive",
            "m": "Multi-line (^ and $ match start/end of each line)",
            "s": "Dot-all (dot matches newline)",
            "x": "Verbose (ignore whitespace and allow comments)",
        },
    }
    return {"result": cheatsheet}


# ──────────────────────── MCP Server Logic ────────────────────────────
async def handle_initialize(args: dict) -> dict:
    """Handle initialization."""
    return {
        "protocolVersion": "2024-11-05",
        "capabilities": {"tools": {}},
        "serverInfo": {"name": "regexlab", "version": "0.1.0"},
    }


async def handle_tools_list(args: dict) -> dict:
    """List available tools."""
    return {
        "tools": [
            {
                "name": "regex_test",
                "description": "Test a regex pattern against a test string, returning matches and groups.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "pattern": {
                            "type": "string",
                            "description": "Regular expression pattern",
                        },
                        "test_string": {
                            "type": "string",
                            "description": "String to test the pattern against",
                        },
                        "flags": {
                            "type": "string",
                            "description": "Regex flags (e.g., 'i' for case-insensitive, 'm' for multiline)",
                            "default": "",
                        },
                    },
                    "required": ["pattern", "test_string"],
                },
            },
            {
                "name": "regex_explain",
                "description": "Break down a regex pattern into explainable parts.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "pattern": {
                            "type": "string",
                            "description": "Regular expression pattern to explain",
                        }
                    },
                    "required": ["pattern"],
                },
            },
            {
                "name": "regex_cheatsheet",
                "description": "Return a regex syntax cheat sheet.",
                "inputSchema": {"type": "object", "properties": {}},
            },
        ]
    }


async def handle_tools_call(args: dict) -> dict:
    """Dispatch tool calls."""
    name = args.get("name")
    args = args.get("arguments", {})
    if name == "regex_test":
        return await handle_regex_test(args)
    elif name == "regex_explain":
        return await handle_regex_explain(args)
    elif name == "regex_cheatsheet":
        return await handle_regex_cheatsheet(args)
    else:
        return {"error": f"Unknown tool: {name}"}


async def main() -> None:
    """Main stdio loop."""
    reader = asyncio.StreamReader()
    protocol = asyncio.StreamReaderProtocol(reader)
    await asyncio.get_event_loop().connect_read_pipe(lambda: protocol, sys.stdin)

    while True:
        line = await reader.readline()
        if not line:
            break
        try:
            request = json.loads(line.decode())
        except json.JSONDecodeError:
            error = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
            print(json.dumps(error))
            continue

        msg_id = request.get("id")
        method = request.get("method")
        params = request.get("params", {})

        if method == "initialize":
            result = await handle_initialize(params)
        elif method == "notifications/initialized":
            # Notification, no response needed
            continue
        elif method == "tools/list":
            result = await handle_tools_list(params)
        elif method == "tools/call":
            result = await handle_tools_call(params)
        else:
            result = {"error": f"Unknown method: {method}"}

        response = {"jsonrpc": "2.0", "id": msg_id, "result": result}
        print(json.dumps(response))
        sys.stdout.flush()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass