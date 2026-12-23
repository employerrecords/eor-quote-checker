#!/usr/bin/env python3
"""Minimal MCP server (stdio) exposing check_eor_quote. No dependencies."""
import json
import sys

from quote_checker import FIELDS, check_quote, to_text

TOOL = {
    "name": "check_eor_quote",
    "description": "Check the contract terms in an Employer of Record quote. Leave out any term the quote does not state.",
    "inputSchema": {
        "type": "object",
        "properties": {
            "provider": {"type": "string"},
            "country": {"type": "string"},
            "annual_salary_usd": {"type": "number", "minimum": 0},
            **{name: {"type": "number", "minimum": 0, "description": label} for name, (label, _) in FIELDS.items()},
        },
        "additionalProperties": False,
    },
}


def handle(message):
    """Return a JSON-RPC response, or None for notifications."""
    if not isinstance(message, dict) or "id" not in message:
        return None
    method, params = message.get("method"), message.get("params") or {}
    reply = {"jsonrpc": "2.0", "id": message["id"]}
    if method == "initialize":
        reply["result"] = {
            "protocolVersion": params.get("protocolVersion", "2025-06-18"),
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "eor-quote-checker", "version": "0.1.0"},
        }
    elif method == "ping":
        reply["result"] = {}
    elif method == "tools/list":
        reply["result"] = {"tools": [TOOL]}
    elif method == "tools/call" and params.get("name") == TOOL["name"]:
        try:
            text, failed = to_text(check_quote(params.get("arguments") or {})), False
        except ValueError as error:
            text, failed = str(error), True
        reply["result"] = {"content": [{"type": "text", "text": text}], "isError": failed}
    else:
        reply["error"] = {"code": -32601, "message": "Method or tool not found"}
    return reply


def main():
    for raw in sys.stdin:
        if not raw.strip():
            continue
        try:
            reply = handle(json.loads(raw))
        except ValueError:
            reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        if reply:
            print(json.dumps(reply), flush=True)


if __name__ == "__main__":
    main()
