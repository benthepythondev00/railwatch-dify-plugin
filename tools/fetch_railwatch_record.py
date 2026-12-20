from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.railwatch_client import RailWatchApiError, call_tool, clean_text, display_error


class FetchRailWatchRecordTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        record_id = clean_text(tool_parameters.get("id"))
        if not record_id:
            yield self.create_text_message("Error: provide a record ID from search_change_monitors.")
            return
        try:
            data = call_tool("fetch", {"id": record_id})
        except RailWatchApiError as exc:
            yield self.create_text_message(f"Error: {display_error(exc)}")
            return

        lines = [
            f"{data.get('title', '')} ({data.get('id', '')})",
            f"URL: {data.get('url', '')}",
        ]
        metadata = data.get("metadata")
        if isinstance(metadata, dict) and metadata:
            lines.append("Metadata: " + ", ".join(f"{key}={value}" for key, value in metadata.items()))
        body = clean_text(data.get("text"))
        if body:
            if len(body) > 4000:
                body = body[:4000] + "\n... (truncated in text output; full record is in the JSON output)"
            lines.append(body)
        yield self.create_json_message(data)
        yield self.create_text_message("\n".join(lines))
