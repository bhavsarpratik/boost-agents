window.STATUS = {
  updated: "2026-11-24T10:42:00Z",
  components: [
    {name: "API", status: "degraded", uptime90: 99.71},
    {name: "Dashboard", status: "operational", uptime90: 99.98},
    {name: "Webhooks", status: "outage", uptime90: 98.40},
    {name: "Authentication", status: "operational", uptime90: 100.0},
    {name: "Billing", status: "operational", uptime90: 99.95},
    {name: "Search", status: "maintenance", uptime90: 99.90}
  ],
  incidents: [
    {title: "Webhook deliveries delayed", impact: "major", started: "2026-11-24T09:58:00Z", resolved: null,
     updates: [
       {at: "2026-11-24T10:40:00Z", state: "identified", body: "A queue consumer deploy regressed throughput. Rolling back."},
       {at: "2026-11-24T10:12:00Z", state: "investigating", body: "Webhook deliveries are delayed by up to 20 minutes."}
     ]},
    {title: "Elevated API latency in EU", impact: "minor", started: "2026-11-24T10:20:00Z", resolved: null,
     updates: [{at: "2026-11-24T10:25:00Z", state: "investigating", body: "p95 latency is elevated for eu-west requests."}]},
    {title: "Search index maintenance", impact: "maintenance", started: "2026-11-24T08:00:00Z", resolved: null,
     updates: [{at: "2026-11-24T08:00:00Z", state: "in progress", body: "Scheduled reindex; search results may be stale until 12:00 UTC."}]},
    {title: "Login failures for SSO users", impact: "major", started: "2026-11-20T14:02:00Z", resolved: "2026-11-20T14:51:00Z",
     updates: [{at: "2026-11-20T14:51:00Z", state: "resolved", body: "An expired IdP certificate was rotated."}]}
  ]
};
