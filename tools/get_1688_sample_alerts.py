from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.railwatch_client import (
    RailWatchApiError,
    call_tool,
    clean_choice,
    clean_int,
    display_error,
)

CHANGE_TYPES = ("all", "price_drop", "moq_drop", "new_supplier", "restock")


class Get1688SampleAlertsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        change_type = clean_choice(tool_parameters.get("change_type"), CHANGE_TYPES, "all")
        limit = clean_int(tool_parameters.get("limit"), 4, 1, 10)
        try:
            data = call_tool(
                "get_1688_sample_alerts",
                {"change_type": change_type, "limit": limit},
            )
        except RailWatchApiError as exc:
            yield self.create_text_message(f"Error: {display_error(exc)}")
            return

        events = data.get("events") or []
        lines = [
            f"RailWatch 1688 sample diffs: {data.get('count', len(events))} event(s), filter={change_type}.",
            f"Landing page: {data.get('landingPage', '')}",
        ]
        for event in events:
            lines.append(
                f"- {event.get('id', '')} | {event.get('change_type', '')} | "
                f"{event.get('title', '')} | {event.get('summary', '')} | {event.get('url', '')}"
            )
        yield self.create_json_message(data)
        yield self.create_text_message("\n".join(lines))
