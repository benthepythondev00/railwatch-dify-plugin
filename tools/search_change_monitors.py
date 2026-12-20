from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.railwatch_client import RailWatchApiError, call_tool, clean_text, display_error


class SearchChangeMonitorsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        query = clean_text(tool_parameters.get("query"))
        try:
            data = call_tool("search", {"query": query})
        except RailWatchApiError as exc:
            yield self.create_text_message(f"Error: {display_error(exc)}")
            return

        results = data.get("results") or []
        lines = [f"RailWatch: {len(results)} match(es) for query '{query or '*'}'."]
        for item in results:
            lines.append(
                f"- {item.get('id', '')} | {item.get('title', '')} | {item.get('url', '')}\n"
                f"  {item.get('text', '')}"
            )
        yield self.create_json_message(data)
        yield self.create_text_message("\n".join(lines))
