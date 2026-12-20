from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.railwatch_client import (
    RailWatchApiError,
    call_tool,
    clean_text,
    display_error,
    format_diff,
    join_fields,
)


class GetVerticalDetailsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        slug = clean_text(tool_parameters.get("slug")) or "1688-image-search-saas"
        try:
            data = call_tool("get_vertical_details", {"slug": slug})
        except RailWatchApiError as exc:
            yield self.create_text_message(f"Error: {display_error(exc)}")
            return

        diffs = data.get("sample_diffs") or []
        lines = [
            f"{data.get('name', '')} ({data.get('slug', '')})",
            f"URL: {data.get('url', '')}",
            f"Description: {data.get('description', '')}",
            f"Tracked fields: {join_fields(data.get('tracked_fields') or [])}",
        ]
        fields_monitored = data.get("fields_monitored") or []
        if fields_monitored:
            lines.append("Fields monitored: " + " | ".join(str(value) for value in fields_monitored))
        lines.append(f"Sample diffs ({len(diffs)}):")
        for diff in diffs:
            if isinstance(diff, dict):
                lines.append(format_diff(diff))
        yield self.create_json_message(data)
        yield self.create_text_message("\n".join(lines))
