"""Unit and optional live checks for the RailWatch Dify tool plugin."""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
from unittest import mock

import yaml

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
if str(PLUGIN_ROOT) not in sys.path:
    sys.path.insert(0, str(PLUGIN_ROOT))

from tools.create_free_monitor import CreateFreeMonitorTool
from tools.fetch_railwatch_record import FetchRailWatchRecordTool
from tools.get_1688_sample_alerts import Get1688SampleAlertsTool
from tools.get_pricing_plans import GetPricingPlansTool
from tools.get_vertical_details import GetVerticalDetailsTool
from tools.list_monitor_verticals import ListMonitorVerticalsTool
from tools import railwatch_client
from tools.search_change_monitors import SearchChangeMonitorsTool


def _invoke(tool_cls, params):
    return list(tool_cls.from_credentials({}).invoke(params))


def _json_and_text(messages):
    json_message = next(m for m in messages if m.type.value == "json")
    text_message = next(m for m in messages if m.type.value == "text")
    return json_message.message.json_object, text_message.message.text


class PluginMetadataTests(unittest.TestCase):
    def test_manifest_and_provider_match_marketplace_rules(self):
        manifest = yaml.safe_load((PLUGIN_ROOT / "manifest.yaml").read_text(encoding="utf-8"))
        provider = yaml.safe_load((PLUGIN_ROOT / "provider" / "railwatch.yaml").read_text(encoding="utf-8"))
        self.assertEqual(manifest["author"], "listingrail")
        self.assertEqual(manifest["name"], "railwatch")
        self.assertEqual(manifest["version"], manifest["meta"]["version"])
        self.assertEqual(manifest["privacy"], "PRIVACY.md")
        self.assertTrue((PLUGIN_ROOT / manifest["privacy"]).is_file())
        self.assertEqual(manifest["repo"], "https://github.com/benthepythondev00/railwatch-dify-plugin")
        self.assertEqual(manifest["network"]["domains"], ["alerts.listingrail.com"])
        self.assertTrue(set(manifest["tags"]).issubset({"business", "search", "finance"}))
        self.assertNotIn("credentials_for_provider", provider)
        self.assertEqual(provider["identity"]["author"], manifest["author"])
        self.assertEqual(provider["identity"]["name"], manifest["name"])
        expected_tools = {
            "search_change_monitors",
            "fetch_railwatch_record",
            "list_monitor_verticals",
            "get_vertical_details",
            "get_1688_sample_alerts",
            "get_pricing_plans",
            "create_free_monitor",
        }
        tool_yamls = [Path(entry) for entry in provider["tools"]]
        self.assertEqual({path.stem for path in tool_yamls}, expected_tools)
        for tool_yaml in tool_yamls:
            doc = yaml.safe_load((PLUGIN_ROOT / tool_yaml).read_text(encoding="utf-8"))
            self.assertEqual(doc["identity"]["author"], "listingrail")
            self.assertEqual(doc["identity"]["name"], tool_yaml.stem)
            source = doc["extra"]["python"]["source"]
            self.assertTrue((PLUGIN_ROOT / source).is_file(), source)
            self.assertTrue((PLUGIN_ROOT / source).with_suffix(".py").is_file(), source)
            self.assertEqual(source, tool_yaml.with_suffix(".py").as_posix())

    def test_readme_has_required_sections_and_links(self):
        readme = (PLUGIN_ROOT / "README.md").read_text(encoding="utf-8")
        for needle in (
            "## Setup",
            "## Credentials",
            "## Connection requirements",
            "## Tools",
            "https://alerts.listingrail.com/mcp/",
            "https://github.com/benthepythondev00/railwatch-dify-plugin",
            "hello@listingrail.com",
        ):
            self.assertIn(needle, readme)
        privacy = (PLUGIN_ROOT / "PRIVACY.md").read_text(encoding="utf-8")
        self.assertIn("does not collect, store, persist, or log", privacy)
        self.assertIn("create_free_monitor", privacy)


class ClientTests(unittest.TestCase):
    def test_helpers_clean_and_format(self):
        self.assertEqual(railwatch_client.clean_int("50", 4, 1, 10), 10)
        self.assertEqual(railwatch_client.clean_int("bad", 4, 1, 10), 4)
        self.assertEqual(railwatch_client.clean_float("nan", 5.0, 0.0, 100.0), 5.0)
        self.assertEqual(railwatch_client.clean_choice("PRICE_DROP", ("all", "price_drop"), "all"), "price_drop")
        self.assertEqual(railwatch_client.clean_choice("bogus", ("all", "price_drop"), "all"), "all")
        line = railwatch_client.format_diff(
            {
                "identity": "listing:zmp-1",
                "change_type": "price_drop",
                "title": "2 Bed",
                "previous_price": 2650,
                "current_price": 2375,
                "delta_pct": -10.38,
                "url": "https://example.com/listing",
            }
        )
        self.assertIn("price 2650 -> 2375", line)
        self.assertIn("delta -10.38%", line)

    def test_call_tool_parses_json_and_sse(self):
        class FakeResponse:
            def __init__(self, body: bytes, content_type: str):
                self._body = body
                self.headers = {"Content-Type": content_type}

            def read(self):
                return self._body

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "result": {"structuredContent": {"ok": True}, "isError": False},
        }
        import json

        raw = json.dumps(payload).encode()
        with mock.patch.object(
            railwatch_client.request, "urlopen", return_value=FakeResponse(raw, "application/json")
        ):
            self.assertEqual(railwatch_client.call_tool("get_pricing_plans", {}), {"ok": True})
        sse = ("data: " + json.dumps(payload) + "\n\n").encode()
        with mock.patch.object(
            railwatch_client.request, "urlopen", return_value=FakeResponse(sse, "text/event-stream")
        ):
            self.assertEqual(railwatch_client.call_tool("get_pricing_plans", {}), {"ok": True})
        error_payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "result": {"structuredContent": {"error": "nope"}, "isError": True},
        }
        with mock.patch.object(
            railwatch_client.request,
            "urlopen",
            return_value=FakeResponse(json.dumps(error_payload).encode(), "application/json"),
        ):
            with self.assertRaises(railwatch_client.RailWatchApiError):
                railwatch_client.call_tool("fetch", {"id": "missing"})


class ToolFormattingTests(unittest.TestCase):
    def test_search_tool(self):
        sample = {
            "results": [
                {
                    "id": "vertical:real-estate-rent-drops",
                    "title": "Real Estate Rent & Price Drops",
                    "url": "https://alerts.listingrail.com/monitors/real-estate-rent-drops/",
                    "text": "Track rentals.",
                }
            ]
        }
        with mock.patch("tools.search_change_monitors.call_tool", return_value=sample) as call:
            data, text = _json_and_text(_invoke(SearchChangeMonitorsTool, {"query": "rent drops"}))
        call.assert_called_once_with("search", {"query": "rent drops"})
        self.assertEqual(data, sample)
        self.assertIn("vertical:real-estate-rent-drops", text)

    def test_fetch_tool(self):
        sample = {
            "id": "vertical:real-estate-rent-drops",
            "title": "Real Estate Rent & Price Drops",
            "url": "https://alerts.listingrail.com/monitors/real-estate-rent-drops/",
            "text": '{"tracked_fields": ["price_min"]}',
            "metadata": {"type": "vertical", "slug": "real-estate-rent-drops"},
        }
        with mock.patch("tools.fetch_railwatch_record.call_tool", return_value=sample):
            data, text = _json_and_text(_invoke(FetchRailWatchRecordTool, {"id": sample["id"]}))
        self.assertEqual(data, sample)
        self.assertIn("type=vertical", text)
        self.assertIn("price_min", text)

    def test_list_tool_caps_text_and_keeps_json(self):
        sample = {
            "brand": "RailWatch by Listingrail",
            "mcpHub": "https://alerts.listingrail.com/mcp/",
            "count": 30,
            "verticals": [
                {
                    "slug": f"v-{index}",
                    "name": f"Vertical {index}",
                    "configured": index % 2 == 0,
                    "url": f"https://alerts.listingrail.com/monitors/v-{index}/",
                    "tracked_fields": ["price_min"],
                }
                for index in range(30)
            ],
        }
        with mock.patch("tools.list_monitor_verticals.call_tool", return_value=sample):
            data, text = _json_and_text(_invoke(ListMonitorVerticalsTool, {"query": ""}))
        self.assertEqual(len(data["verticals"]), 30)
        self.assertIn("Showing first 25 of 30", text)
        self.assertNotIn("v-29", text)

    def test_vertical_details_tool(self):
        sample = {
            "slug": "real-estate-rent-drops",
            "name": "Real Estate Rent & Price Drops",
            "url": "https://alerts.listingrail.com/monitors/real-estate-rent-drops/",
            "description": "Track rentals.",
            "tracked_fields": ["price_min", "price_max"],
            "fields_monitored": ["price_min (minimum monthly rent in USD)"],
            "sample_diffs": [
                {
                    "identity": "listing:zmp-1",
                    "change_type": "price_drop",
                    "title": "2 Bed",
                    "previous_price": 2650,
                    "current_price": 2375,
                    "delta_pct": -10.38,
                }
            ],
        }
        with mock.patch("tools.get_vertical_details.call_tool", return_value=sample):
            data, text = _json_and_text(_invoke(GetVerticalDetailsTool, {"slug": "real-estate-rent-drops"}))
        self.assertEqual(data, sample)
        self.assertIn("price 2650 -> 2375", text)
        self.assertIn("price_min", text)

    def test_1688_tool_filters_and_caps(self):
        sample = {"count": 1, "landingPage": "https://alerts.listingrail.com/mcp/1688-image-search/", "events": [
            {"id": "evt_1688_001", "change_type": "price_drop", "title": "Stand", "summary": "Dropped", "url": "https://detail.1688.com/offer/1.html"}
        ]}
        with mock.patch("tools.get_1688_sample_alerts.call_tool", return_value=sample) as call:
            data, text = _json_and_text(_invoke(Get1688SampleAlertsTool, {"change_type": "price_drop", "limit": 99}))
        call.assert_called_once_with("get_1688_sample_alerts", {"change_type": "price_drop", "limit": 10})
        self.assertEqual(data, sample)
        self.assertIn("evt_1688_001", text)

    def test_pricing_tool(self):
        sample = {
            "brand": "RailWatch by Listingrail",
            "pricingUrl": "https://alerts.listingrail.com/#pricing",
            "plans": [
                {"name": "Free Trial", "monthly_usd": 0, "annual_usd": 0, "max_watches": 3, "min_interval_minutes": 360, "channels": ["email"]},
                {"name": "Pro", "monthly_usd": 29, "annual_usd": 278, "max_watches": 35, "min_interval_minutes": 5, "channels": ["email", "webhook"]},
            ],
        }
        with mock.patch("tools.get_pricing_plans.call_tool", return_value=sample):
            data, text = _json_and_text(_invoke(GetPricingPlansTool, {}))
        self.assertEqual(data, sample)
        self.assertIn("Pro: $29/mo, $278/yr; 35 watches", text)


class CreateFreeMonitorTests(unittest.TestCase):
    def test_rejects_invalid_email_without_network(self):
        with mock.patch("tools.create_free_monitor.call_tool") as call:
            messages = _invoke(CreateFreeMonitorTool, {"email": "bad", "query": "Austin", "vertical_slug": "real-estate-rent-drops"})
        call.assert_not_called()
        self.assertIn("valid email", messages[0].message.text)

    def test_requires_query_and_slug(self):
        with mock.patch("tools.create_free_monitor.call_tool") as call:
            messages = _invoke(CreateFreeMonitorTool, {"email": "you@example.com", "query": "", "vertical_slug": ""})
        call.assert_not_called()
        self.assertIn("query and vertical_slug are required", messages[0].message.text)

    def test_success_formats_watch_and_dashboard_url(self):
        sample = {
            "ok": True,
            "watchId": "wat_abc",
            "vertical": "real-estate-rent-drops",
            "query": "Austin TX 2 bed",
            "intervalMinutes": 360,
            "channel": "email",
            "plan": "free",
            "sharedSubscribers": 2,
            "dashboardUrl": "https://alerts.listingrail.com/app?token=tok_example",
        }
        params = {
            "email": "You@Example.com",
            "query": "Austin TX 2 bed",
            "vertical_slug": "Real-Estate-Rent-Drops",
            "name": "Austin 2BR",
            "min_drop_pct": 7.5,
        }
        with mock.patch("tools.create_free_monitor.call_tool", return_value=sample) as call:
            data, text = _json_and_text(_invoke(CreateFreeMonitorTool, params))
        call.assert_called_once_with(
            "create_free_monitor",
            {
                "email": "you@example.com",
                "query": "Austin TX 2 bed",
                "vertical_slug": "real-estate-rent-drops",
                "min_drop_pct": 7.5,
                "name": "Austin 2BR",
            },
        )
        self.assertEqual(data, sample)
        self.assertIn("Watch ID: wat_abc", text)
        self.assertIn("Dashboard magic link (keep private)", text)


@unittest.skipUnless(os.environ.get("RAILWATCH_LIVE") == "1", "set RAILWATCH_LIVE=1 for live API checks")
class LiveApiTests(unittest.TestCase):
    def test_live_read_only_tools(self):
        search_data, search_text = _json_and_text(_invoke(SearchChangeMonitorsTool, {"query": "rent drops"}))
        self.assertGreater(len(search_data["results"]), 0)
        first_id = search_data["results"][0]["id"]
        self.assertIn(first_id, search_text)

        fetch_data, _ = _json_and_text(_invoke(FetchRailWatchRecordTool, {"id": first_id}))
        self.assertEqual(fetch_data["id"], first_id)

        list_data, _ = _json_and_text(_invoke(ListMonitorVerticalsTool, {"query": "rent"}))
        self.assertGreater(list_data["count"], 0)

        details_data, _ = _json_and_text(
            _invoke(GetVerticalDetailsTool, {"slug": "real-estate-rent-drops"})
        )
        self.assertEqual(details_data["slug"], "real-estate-rent-drops")
        self.assertGreater(len(details_data["sample_diffs"]), 0)

        alerts_data, _ = _json_and_text(
            _invoke(Get1688SampleAlertsTool, {"change_type": "price_drop", "limit": 2})
        )
        self.assertGreaterEqual(alerts_data["count"], 1)

        pricing_data, _ = _json_and_text(_invoke(GetPricingPlansTool, {}))
        self.assertEqual(len(pricing_data["plans"]), 4)

    def test_live_create_monitor_validation_path(self):
        messages = _invoke(
            CreateFreeMonitorTool,
            {"email": "not-an-email", "query": "Austin TX", "vertical_slug": "real-estate-rent-drops"},
        )
        self.assertIn("valid email", messages[0].message.text)


if __name__ == "__main__":
    unittest.main()
