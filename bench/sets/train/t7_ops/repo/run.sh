#!/bin/sh
# Start the service (used by the deploy unit).
cd "$(dirname "$0")"
exec python3 -m server
