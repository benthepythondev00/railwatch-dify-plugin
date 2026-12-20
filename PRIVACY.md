# Privacy Policy for RailWatch Dify Plugin

Last updated: 2026-12-20

This plugin is operated by Listingrail. It connects Dify to the RailWatch change-monitor API at `https://alerts.listingrail.com/mcp`.

## Data the plugin sends

When a tool runs, the plugin sends the tool parameters you provide to `alerts.listingrail.com` over HTTPS: search keywords, a record identifier, a vertical slug, a 1688 change-type filter, or a row limit. When `create_free_monitor` runs, the plugin sends the alert email address, the target query, the vertical slug, an optional watch label, and the minimum price-drop percentage.

The plugin does not send your prompts, conversation history, Dify project data, or any other workspace content. The plugin has no API key or credential fields.

## Data the plugin receives

Read-only tools receive public RailWatch catalog records, tracked field lists, sample field-level diffs, sample 1688 factory diff events, and live plan pricing. `create_free_monitor` receives a watch ID, vertical slug, query, check interval, plan name, shared-query subscriber count, and a private dashboard magic link for the email address used to create the watch.

## Storage and logging

The plugin does not collect, store, persist, or log tool inputs, tool outputs, email addresses, or dashboard links on its runtime host. Requests are processed in memory and returned to Dify. Dify may retain tool inputs and outputs in your own workflow run logs according to your Dify configuration.

When you call `create_free_monitor`, Listingrail stores the email address and monitor configuration to run the scheduled check and deliver alerts. The returned dashboard link contains a session token that grants access to that RailWatch account; treat it as private.

## Third parties

Requests go only to `alerts.listingrail.com`, operated by Listingrail. RailWatch fetches public listing, price, job, and market data from its own source integrations; the plugin itself does not contact those sources or any other third party. The plugin does not share data with any other party.

## Contact

Questions about this policy: hello@listingrail.com
