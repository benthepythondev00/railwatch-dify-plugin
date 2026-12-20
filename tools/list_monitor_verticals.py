from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.railwatch_client import RailWatchApiError, call_tool, clean_text, display_error, join_fields


class ListMonitorVerticalsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        query = clean_text(tool_parameters.get("query"))
        arguments = {"query": query} if query else {}
        try:
            data = call_tool("list_monitor_verticals", arguments)
        except RailWatchApiError as exc:
            yield self.create_text_message(f"Error: {display_error(exc)}")
            return

        verticals = data.get("verticals") or []
        count = data.get("count", len(verticals))
        lines = [
            f"{data.get('brand', 'RailWatch')}: {count} vertical(s) matched "
            f"(hub: {data.get('mcpHub', '')})."
        ]
        shown = verticals[:25]
        for vertical in shown:
            lines.append(
                f"- {vertical.get('slug', '')} | {vertical.get('name', '')} | "
                f"configured={'yes' if vertical.get('configured') else 'no'} | "
                f"{vertical.get('url', '')} | fields: {join_fields(vertical.get('tracked_fields') or [])}"
            )
        if count > len(shown):
            lines.append(f"Showing first {len(shown)} of {count}; add a query filter to narrow the list.")
        yield self.create_json_message(data)
        yield self.create_text_message("\n".join(lines))
