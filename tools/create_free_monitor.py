from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.railwatch_client import (
    RailWatchApiError,
    call_tool,
    clean_float,
    clean_text,
    display_error,
)


class CreateFreeMonitorTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        email = clean_text(tool_parameters.get("email")).lower()
        query = clean_text(tool_parameters.get("query"))
        vertical_slug = clean_text(tool_parameters.get("vertical_slug")).lower()
        name = clean_text(tool_parameters.get("name"))
        min_drop_pct = clean_float(tool_parameters.get("min_drop_pct"), 5.0, 0.0, 100.0)

        if not email or "@" not in email:
            yield self.create_text_message("Error: provide a valid email address for alerts.")
            return
        if not query or not vertical_slug:
            yield self.create_text_message(
                "Error: query and vertical_slug are required. Call list_monitor_verticals first."
            )
            return

        arguments: dict[str, Any] = {
            "email": email,
            "query": query,
            "vertical_slug": vertical_slug,
            "min_drop_pct": min_drop_pct,
        }
        if name:
            arguments["name"] = name
        try:
            data = call_tool("create_free_monitor", arguments)
        except RailWatchApiError as exc:
            yield self.create_text_message(f"Error: {display_error(exc)}")
            return

        lines = [
            "RailWatch free monitor created.",
            f"Watch ID: {data.get('watchId', '')}",
            f"Vertical: {data.get('vertical', '')}",
            f"Query: {data.get('query', '')}",
            f"Plan: {data.get('plan', 'free')}; check every {data.get('intervalMinutes', '')} minutes; "
            f"channel: {data.get('channel', 'email')}",
        ]
        if data.get("sharedSubscribers") is not None:
            lines.append(f"Shared query subscribers: {data.get('sharedSubscribers')}")
        if data.get("dashboardUrl"):
            lines.append(f"Dashboard magic link (keep private): {data.get('dashboardUrl')}")
        yield self.create_json_message(data)
        yield self.create_text_message("\n".join(lines))
