# RailWatch for Dify

RailWatch gives Dify agents, Chatflows, and Workflows access to 88 live change-monitor verticals and their structured field-level diffs: rent drops, Best Buy Open-Box arrivals, 1688 factory price cuts and MOQ drops, Amazon bestsellers, job boards, hiring tech stacks, Yahoo Finance signals, Reddit keywords, and more. The plugin calls the fixed RailWatch MCP endpoint at `https://alerts.listingrail.com/mcp` and exposes seven tools.

The plugin is for e-commerce sellers and sourcing teams, real estate researchers, recruiters, equity analysts, and operators who want price, stock, listing, or market changes surfaced inside Dify without maintaining a scraper.

## Setup

1. Install **RailWatch** from the Dify Marketplace.
2. Add any of the seven tools to an Agent, Chatflow, or Workflow.
3. No API key is required. Call `list_monitor_verticals` to find a configured vertical slug, then use `create_free_monitor` with an alert email address to start a free watch.

## Credentials

- **No API key or account credential is required for this plugin.** Every included tool calls a public RailWatch MCP tool.
- `create_free_monitor` creates a live Free Trial watch ($0/mo, 3 watches, checks every 6 hours, email alerts, no card required) and returns a private dashboard link.
- Paid plans are optional and handled on the RailWatch website: Starter $9/mo (10 watches, 15-minute checks, Email, Slack, Discord, Telegram), Pro $29/mo (35 watches, 5-minute checks, HMAC-SHA256 signed webhooks), Agency $99/mo (150 watches, white-label, API). Annual prepay is 20% off ($86, $278, $950 per year).

## Connection requirements

Outbound HTTPS access to `alerts.listingrail.com` on port 443 is required. No other host is contacted by the plugin. Requests use a 30 second timeout and JSON-RPC 2.0 over Streamable HTTP. The package declares only `alerts.listingrail.com` under `network.domains`.

## Tools

| Tool | What it does |
| --- | --- |
| `search_change_monitors` | Search all live verticals, open sample datasets, and 1688 factory diff events. Returns record IDs, titles, canonical URLs, and one-line descriptions. |
| `fetch_railwatch_record` | Fetch the full tracked fields, sample diffs, metadata, and canonical URL for a record ID such as `vertical:real-estate-rent-drops` or `alert:evt_1688_001`. |
| `list_monitor_verticals` | List live verticals with slug, name, configured flag, URL, and tracked fields, optionally filtered by a substring such as `rent`, `amazon`, or `1688`. |
| `get_vertical_details` | Return tracked fields, fields monitored, canonical URL, and up to four sample field-level diffs for one vertical slug. |
| `get_1688_sample_alerts` | Return sample 1688 Image Search and factory wholesale diff events (price drop, MOQ drop, new supplier, restock) with CNY and USD prices, no key required. |
| `get_pricing_plans` | Return verified live pricing tiers, watch limits, check intervals, annual rates, and alert channels. |
| `create_free_monitor` | Create a live Free Trial monitor for an email address and target query on a configured vertical. Returns the watch ID, interval, plan, and private dashboard link. |

## Usage examples

- "What rent and Best Buy Open-Box monitors does RailWatch support, and which fields do they track?"
- "Show a real sample diff for the Real Estate Rent & Price Drops vertical, including the previous and current rent."
- "What 1688 factory price drops or MOQ reductions are in the sample events?"
- "What does RailWatch cost, and which plan includes signed webhooks?"
- "Create a free email monitor for Austin 2-bedroom apartments under $2,500 on the real-estate-rent-drops vertical."

### In a workflow

1. Add a **List Live Change-Monitor Verticals** node and filter for the source you need (for example `1688` or `rent`).
2. Pass a returned `slug` to **Get Monitor Vertical Details & Sample Diffs** or **Create a Free RailWatch Change Monitor**.
3. Map the tool `json` output into an LLM or Code node. Each vertical includes `slug`, `configured`, `name`, `url`, `tracked_fields`, and `sample_diffs`; each sample diff includes `identity`, `change_type`, `title`, previous and current values, `delta_pct`, and `url`.
4. Ask the user for an email address before calling `create_free_monitor`, and treat the returned `dashboardUrl` as a private link.

## Data sources

RailWatch runs 88 live monitor verticals through shared upstream polling, where subscribers watching the same query share one upstream fetch. Alert channels on the product are Email, Slack, Discord, Telegram, and HMAC-SHA256 signed JSON webhooks. The plugin itself returns public vertical metadata, sample diffs, sample 1688 events, and plan pricing, and can create one free email watch per call.

## Limitations

- The plugin uses the public RailWatch MCP tools. Account tools that require OAuth 2.1 sign-in on the MCP endpoint (`list_my_monitors`, `get_recent_alerts`, `pause_my_monitor`) are not included. Use the dashboard magic link returned by `create_free_monitor` to manage a monitor.
- `get_1688_sample_alerts` returns sample events that show the diff schema, not live alerts from a user's own watch.
- `create_free_monitor` creates a free email monitor only (3 watches, 6-hour checks). Slack, Discord, Telegram, signed webhooks, faster polling, and extra watches are configured on the RailWatch website after signup.
- Vertical count and plan prices reflect the live API on 2026-12-20. Read them with `get_pricing_plans`.
- The plugin does not fetch arbitrary URLs itself. It sends the target query to the fixed RailWatch API, which validates it per vertical.

## Links

- Website: https://alerts.listingrail.com/
- API and MCP documentation: https://alerts.listingrail.com/mcp/
- Privacy policy: https://alerts.listingrail.com/privacy
- Terms of service: https://alerts.listingrail.com/terms
- Source repository: https://github.com/benthepythondev00/railwatch-dify-plugin
- Contact: hello@listingrail.com
