#!/bin/sh
# Page the on-call rotation by hand (see runbooks/paging.md):
#   ops/page_oncall.sh "db-3 primary failing over, need eyes"
cd "$(dirname "$0")/.." || exit 1
exec python3 -m alerting.cli send --to "${ONCALL:-oncall-infra}" --channel slack --level critical "$@"
