# quotes-api

Public quotes API (`GET /v1/quotes?symbol=...`). Every API key is limited to
`RATE_LIMIT_PER_MIN` requests per minute (60 on the standard plan) and gets
HTTP 429 beyond that.

Production: one VM (`api-1`), gunicorn behind the load balancer, see
`gunicorn.conf.py` and `deploy/quotes-api.service`. Request logs are shipped
daily to `logs/access-YYYY-MM-DD.log`.

Local:

    python3 -m unittest discover -s tests
    python3 -c "from wsgiref.simple_server import make_server; from api.app import app; make_server('127.0.0.1', 8070, app).serve_forever()"
