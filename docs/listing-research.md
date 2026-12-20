## RailWatch Change-Monitor Alerts - Dify Plugin Marketplace (2026-12-20)

# Listing research: RailWatch (Dify Plugin Marketplace)

Date: 2026-12-20
Store: Dify Plugin Marketplace (https://marketplace.dify.ai/, repository https://github.com/langgenius/dify-plugins)

Package: `docs/cross-list/dify-railwatch/` (listing.json, pr-body.md, submission-form-values.md, other-destinations.md, railwatch-0.1.0.difypkg, plugin/, icon-512.png, cover-1280x720.png, screenshots/, live-run.json; guarded by `tests/test_dify_railwatch_package.py`). Source repository: https://github.com/benthepythondev00/railwatch-dify-plugin. Submission status: PR https://github.com/langgenius/dify-plugins/pull/4396 open (one new `.difypkg` file); public plugin detail API returned HTTP 404 on 2026-12-20, not live yet.

### Search terms

Dify Marketplace has no public GET search API; ranks read through `POST https://marketplace.dify.ai/api/v1/plugins/search/advanced` sorted by install count on 2026-12-20. RailWatch is not listed, so it ranks nowhere yet.

- `website change monitor`: rank before: not found of 187 (top result Anakin, 713 installs)
- `web monitoring`: rank before: not found of 224 (top result Anakin, 713 installs)
- `price drop alerts`: rank before: not found of 209 (top result Scavio, 146 installs)
- `monitoring`: rank before: not found of 43 (top result arcmira/arcmira, 60 installs)
- `1688`: rank before: not found of 2 (dianleida/dianleida 31 installs, okdata/okdata 120 installs)
- `alerts`: rank before: not found of 18 (listingrail/grantpulse is the only Listingrail result with 2 installs)
- `listingrail`: 2 live plugins only, listingrail/fmcsa_carrierfeed (3 installs) and listingrail/grantpulse (2 installs); managed_data_feeds is PR #4372 pending and not live.
- `railwatch`: 0 of 0 results.

### Rivals

All six listings opened through the Marketplace detail API on 2026-12-20; prices shown on Dify are plugin install prices (all free), vendor API pricing is not displayed on the listing.

- [Anakin](https://marketplace.dify.ai/plugin/anakin/anakin): "Web scraping and AI-powered search API for extracting data from any website"; free plugin (vendor API pricing not shown on Dify); 713 installs; version 0.1.1; leads with generic web scraping and AI search.
- [Bright Data Web Scraper](https://marketplace.dify.ai/plugin/idanvilenski/brightdata): "A comprehensive web scraping and data extraction plugin powered by Bright Data with intelligent auto-detection. Supports 20+ platforms including Amazon, LinkedIn, Instagram, YouTube, and more."; free plugin; 6,169 installs; version 0.1.0; leads with broad scraping and platform detection.
- [Scavio](https://marketplace.dify.ai/plugin/scavio/scavio): "One API key for real-time search and structured data from 31 sites - Google, YouTube, Amazon, ... Zillow, Redfin, ... plus extract, which reads any URL as HTML, Markdown or text."; free plugin; 146 installs; version 0.4.0; leads with 31-site search and arbitrary URL extract.
- [Apify](https://marketplace.dify.ai/plugin/apify/apify-integration): "Apify is the largest marketplace of tools for web scraping, automation, and data for AI."; free plugin; 1,133 installs; version 1.3.1; leads with the Apify actor marketplace.
- [DianLeiDa 1688 Sourcing](https://marketplace.dify.ai/plugin/dianleida/dianleida): "Connect Dify to DianLeiDa ... for 1688 product sourcing: product search, rankings, single-product analysis, ... product/shop monitoring."; free plugin; 31 installs; version 1.1.2; leads with 1688 sourcing analysis and monitoring.
- [Asin](https://marketplace.dify.ai/plugin/asindotdev/asin): "Amazon prices from Asin: search 11 Amazon stores, read a product's price history and its sellers' offers, and add products to a watchlist that checks prices and emails on drops."; free plugin; 36 installs; version 0.0.1; leads with Amazon price history and watchlist emails.

### Applied

- Title: `RailWatch` (plugin name `railwatch`, author `listingrail`, plugin id `listingrail/railwatch`)
- Headline (60-char tagline, 55 chars): `Field-level change alerts for prices, jobs and listings`
- Description (260-char field, 238 chars): `Search 88 live change-monitor verticals for rent drops, Best Buy Open-Box, 1688 factory prices, Amazon bestsellers, jobs and market signals. Inspect field-level diffs, read live plans, or create a free email monitor from Dify. No API key.`
- Manifest description (188 chars): `Search 88 live change-monitor verticals, inspect field-level price, stock, rent and hiring diffs, view sample 1688 factory alerts, read verified plans, and create a free RailWatch monitor.`
- Tags: `business`, `search`, `finance` (Dify controlled vocabulary, 3 tags).
- Why: the Marketplace has no dedicated change-monitor or price-drop alert plugin. The closest listings are generic scraping and search APIs, an actor marketplace, a 1688 sourcing suite, and an Amazon-only price watchlist. The RailWatch listing leads with structured field-level diffs across 88 verticals, keyless read-only tools, public sample 1688 factory diffs, live plan introspection, and free email monitor creation from Dify without an API key.

### Feature baseline

- Source repository link and README setup, usage, credentials and connection sections: baseline (6 of 6 Marketplace requirements; 5 of 6 rivals show a public repository, Bright Data listing shows none); ours: yes, validated by the Marketplace toolkit with 0 blocking errors.
- Provider with multiple tool definitions: baseline (6 of 6); ours: yes, 7 tools in `provider/railwatch.yaml`, checked by `tests/test_plugin.py::PluginMetadataTests`.
- Keyless read-only tools and free email watch creation without an API key: differentiator (0 of 6 rival listings describe a keyless path; they require vendor API keys or accounts); ours: yes, 6 read-only tools need no key and `create_free_monitor` needs only an email address, tested live and by unit tests.
- Structured field-level diffs instead of scraped pages or raw HTML: differentiator (0 of 6 rivals publish named before/after fields; Scavio, Bright Data and Anakin return scraped content, Asin has Amazon price history, DianLeiDa has 1688 sourcing); ours: yes, `get_vertical_details` returns tracked fields and sample diffs, and `get_1688_sample_alerts` returns CNY/USD price and MOQ diffs, tested by `tests/test_plugin.py::ToolFormattingTests`.
- Watchlist or monitor creation: baseline (2 of 6: Asin adds products to a price watchlist, DianLeiDa lists product/shop monitoring); ours: yes, `create_free_monitor` creates a live Free Trial email monitor (3 watches, 6-hour checks, no card), tested by mocked success path and live validation path; success path not run live to avoid unsolicited email.
- Alert channels on the product: Email baseline (2 of 6; Asin emails on drops, RailWatch account email alerts), Slack/Discord/Telegram/signed webhooks differentiator (0 of 6 Dify listings name these channels; notification plugins are separate Dify plugins); ours: email via `create_free_monitor`; Slack, Discord, Telegram and HMAC-SHA256 signed webhooks are on paid RailWatch plans configured on the site, documented in README.
- 1688 factory price and MOQ sample diffs: differentiator (only DianLeiDa lists 1688 sourcing; none shows public field-level factory diff samples); ours: yes, `get_1688_sample_alerts` returned `evt_1688_001` (CNY 46.50 to 38.80, MOQ 50) live on 2026-12-20.
- Live plan introspection (`get_pricing_plans`): differentiator (0 of 6 rivals expose plan prices as a tool); ours: yes, live call returned 4 plans (Free $0, Starter $9/mo, Pro $29/mo, Agency $99/mo; annual $0, $86, $278, $950).
- OAuth account monitor management: ours: missing by design (MCP account tools `list_my_monitors`, `get_recent_alerts`, `pause_my_monitor` need OAuth 2.1 and are excluded; users manage via returned dashboard link).
- Arbitrary URL fetch or scraping: baseline (3 of 6: Scavio extract, Bright Data web scraper, Anakin any website); ours: missing by design (plugin contacts only the fixed HTTPS host `alerts.listingrail.com`, 30 second timeout; the API validates each target query per vertical).

### AI search (GEO/AEO)

- "Is there a Dify plugin for website change monitoring and price drop alerts?": answered by the README intro and manifest description (88 live change-monitor verticals, field-level diffs).
- "How do I create a free rent or price drop alert in Dify without an API key?": answered by README Credentials and Tools table (`create_free_monitor`, $0/mo, 3 watches, checks every 6 hours, email alerts, no card).
- "Which websites or data sources can RailWatch monitor in Dify?": answered by README Tools and Data sources (rent drops, Best Buy Open-Box, 1688 factory offers, Amazon bestsellers, jobs, hiring tech stacks, Yahoo Finance, Reddit, Airbnb, Cars.com).
- "What is included in a RailWatch alert diff?": answered by README workflow section and `get_vertical_details` output (`identity`, `change_type`, `title`, previous and current values, `delta_pct`, `url`).
- "How much does RailWatch cost?": answered by README Credentials and `get_pricing_plans` (Free $0, Starter $9/mo, Pro $29/mo, Agency $99/mo; 20% off annual).
- "Can AI assistants or Dify workflows call RailWatch directly?": answered by README intro and Connection requirements (`https://alerts.listingrail.com/mcp`, Streamable HTTP JSON-RPC 2.0).

### Rank after live

(submitted 2026-12-20: Dify Marketplace PR https://github.com/langgenius/dify-plugins/pull/4396 is open; public plugin detail API https://marketplace.dify.ai/api/v1/plugins/listingrail/railwatch returned HTTP 404 on 2026-12-20, so the listing is not live yet. Day 7 and day 30 rank reads are appended here by the engine after the public listing is live)
