# gunicorn settings for api-1 (see deploy/quotes-api.service)
bind = "127.0.0.1:8070"
workers = 4
threads = 2
worker_class = "gthread"
max_requests = 20000
max_requests_jitter = 2000
timeout = 30
accesslog = None  # api.app logs its own access lines
