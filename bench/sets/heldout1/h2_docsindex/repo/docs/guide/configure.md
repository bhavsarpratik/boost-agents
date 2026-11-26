---
title: Configure
---
# Configure

The agent reads `relay.toml` from the working directory. Set `upstream` to
the collector address and `buffer_mb` to the in-memory buffer size.

| key        | default | meaning                      |
|------------|---------|------------------------------|
| upstream   | none    | collector host:port          |
| buffer_mb  | 64      | in-memory buffer before spill |
| spill_dir  | ./spill | where overflow is written    |

See the [CLI reference](../reference/cli.md#flags) for flag overrides, or go
back [home](../index.md).
