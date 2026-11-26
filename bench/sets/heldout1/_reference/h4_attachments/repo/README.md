# attachments

Internal file service behind the support portal. Serves uploaded customer
attachments to agents.

    sh run.sh                       # ATT_PORT (default 8090), ATT_ROOT (default data/uploads)
    python3 -m unittest discover -s tests

Endpoints:

- `GET /files/<path>` - download an attachment under the uploads root
- `GET /preview?file=<path>` - first 2 KB of a text attachment, for the
  portal's hover preview
- `GET /health`

The portal proxies `/files/` and `/preview` to the public support site, so
both are reachable from the internet (agents are authenticated by the
portal, not by this service).

`config/settings.ini` holds the portal signing key and the admin token used
by the nightly sync. Rotation runbook: `ops/runbooks/rotate-attachments.md`
in the infra repo.

Access logs go to `logs/access.log` (combined format).
