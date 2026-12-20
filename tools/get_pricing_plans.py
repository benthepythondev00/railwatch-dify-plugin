from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.railwatch_client import RailWatchApiError, call_tool, display_error


class GetPricingPlansTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        try:
            data = call_tool("get_pricing_plans", {})
        except RailWatchApiError as exc:
            yield self.create_text_message(f"Error: {display_error(exc)}")
            return

        plans = data.get("plans") or []
        lines = [f"{data.get('brand', 'RailWatch')} pricing ({data.get('pricingUrl', '')}):"]
        for plan in plans:
            lines.append(
                f"- {plan.get('name', '')}: ${plan.get('monthly_usd', 0)}/mo, "
                f"${plan.get('annual_usd', 0)}/yr; {plan.get('max_watches', '')} watches; "
                f"check every {plan.get('min_interval_minutes', '')} min; "
                f"channels: {', '.join(plan.get('channels') or [])}"
            )
        yield self.create_json_message(data)
        yield self.create_text_message("\n".join(lines))
