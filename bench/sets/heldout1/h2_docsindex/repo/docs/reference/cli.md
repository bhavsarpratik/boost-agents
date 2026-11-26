---
title: CLI reference
slug: cli
---
# CLI reference

## Flags

- `--config PATH` read configuration from PATH instead of `relay.toml`
- `--upstream HOST:PORT` override the collector address
- `--buffer-mb N` override the buffer size
- `--dry-run` parse configuration and exit

Exit status is non-zero when the configuration is invalid. See
[configure](../guide/configure.md) for the file format and the
[project site](https://example.com/relay) for release notes.
