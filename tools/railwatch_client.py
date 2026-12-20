"""Minimal JSON-RPC client for the RailWatch remote MCP endpoint (stdlib only)."""

from __future__ import annotations

import json
from typing import Any, Iterable
from urllib import error, request

MCP_ENDPOINT = "https://alerts.listingrail.com/mcp"
REQUEST_TIMEOUT_SECONDS = 30
PLUGIN_VERSION = "0.1.0"


class RailWatchApiError(RuntimeError):
    """Raised when RailWatch returns an error or an unusable response."""


def _decode_body(raw: bytes, content_type: str) -> dict[str, Any]:
    text = raw.decode("utf-8", errors="replace").strip()
    if "text/event-stream" in content_type or text.startswith("data:"):
        chunks = [line[5:].strip() for line in text.splitlines() if line.startswith("data:")]
        text = chunks[-1] if chunks else ""
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise RailWatchApiError("RailWatch returned a non-JSON response.") from exc
    if not isinstance(payload, dict):
        raise RailWatchApiError("RailWatch returned an unexpected response shape.")
    return payload


def _extract_result(payload: dict[str, Any]) -> dict[str, Any]:
    rpc_error = payload.get("error")
    if rpc_error:
        message = rpc_error.get("message") if isinstance(rpc_error, dict) else str(rpc_error)
        raise RailWatchApiError(f"RailWatch error: {message}")

    result = payload.get("result")
    if not isinstance(result, dict):
        raise RailWatchApiError("RailWatch response is missing a result object.")

    structured = result.get("structuredContent")
    if isinstance(structured, dict):
        data = structured
    else:
        content = result.get("content") or []
        text = ""
        if isinstance(content, list) and content and isinstance(content[0], dict):
            text = str(content[0].get("text") or "")
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise RailWatchApiError("RailWatch tool result was not valid JSON.") from exc
        if not isinstance(data, dict):
            raise RailWatchApiError("RailWatch tool result was not an object.")

    if result.get("isError") or data.get("error"):
        message = data.get("error") or "The RailWatch API reported an error."
        raise RailWatchApiError(f"RailWatch error: {message}")
    return data


def call_tool(tool_name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": tool_name, "arguments": dict(arguments or {})},
    }
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": f"railwatch-dify-plugin/{PLUGIN_VERSION}",
    }
    req = request.Request(
        MCP_ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with request.urlopen(req, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            raw = response.read()
            content_type = response.headers.get("Content-Type", "")
    except error.HTTPError as exc:
        raise RailWatchApiError(f"RailWatch HTTP {exc.code}. Try again later.") from exc
    except error.URLError as exc:
        raise RailWatchApiError(
            f"Could not reach RailWatch: {getattr(exc, 'reason', 'network error')}"
        ) from exc
    except TimeoutError as exc:
        raise RailWatchApiError("RailWatch timed out after 30 seconds.") from exc

    return _extract_result(_decode_body(raw, content_type))


def clean_int(value: Any, default: int, minimum: int, maximum: int) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        parsed = default
    return max(minimum, min(maximum, parsed))


def clean_float(value: Any, default: float, minimum: float, maximum: float) -> float:
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        parsed = default
    if parsed != parsed:
        parsed = default
    return max(minimum, min(maximum, parsed))


def clean_text(value: Any) -> str:
    return str(value or "").strip()


def clean_choice(value: Any, allowed: tuple[str, ...], default: str) -> str:
    text = str(value or "").strip().lower()
    return text if text in allowed else default


def format_value(value: Any) -> str:
    return "not set" if value is None or value == "" else str(value)


def format_diff(diff: dict[str, Any]) -> str:
    parts: list[str] = []
    for key in ("identity", "change_type", "title"):
        if diff.get(key):
            parts.append(str(diff[key]))
    if "previous_price" in diff or "current_price" in diff:
        parts.append(
            f"price {format_value(diff.get('previous_price'))} -> {format_value(diff.get('current_price'))}"
        )
    if "old_price" in diff or "new_price" in diff:
        parts.append(
            f"price {format_value(diff.get('old_price'))} -> {format_value(diff.get('new_price'))}"
        )
    if diff.get("delta_pct") is not None:
        parts.append(f"delta {diff.get('delta_pct')}%")
    if diff.get("summary"):
        parts.append(str(diff["summary"]))
    if diff.get("url"):
        parts.append(str(diff["url"]))
    return "- " + " | ".join(part for part in parts if part)


def join_fields(values: Iterable[Any]) -> str:
    return ", ".join(str(value) for value in values if value)


def display_error(exc: Exception) -> str:
    return str(exc) if isinstance(exc, RailWatchApiError) else "RailWatch request failed."
