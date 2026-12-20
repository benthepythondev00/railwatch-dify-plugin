from __future__ import annotations

from typing import Any

from dify_plugin import ToolProvider


class RailWatchProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        # All plugin tools call public RailWatch MCP tools and need no API key.
        return None
