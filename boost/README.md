# boost (plugin)

One plugin for every supported model. It holds a shared skill and one Stop
hook; the hook reads which model is running and applies that model's tested
review, or does nothing if there is none.

| Path | What |
|---|---|
| `skills/boost/` | The `boost` skill: shared working guidance for any model |
| `hooks/hooks.json` | Registers the Stop hook with Codex |
| `hooks/dispatch.py` | Picks the review for the running model from `models/` |
| `models/codex/<model-id>/` | One folder per boosted Codex model: `review.py`, README, CHANGELOG |
| `models/claude/` | Reserved for Claude Code models |

## Boosted models

| Harness | Model ID | Review | Details |
|---|---|---|---|
| Codex | `gpt-6.2-sol` | v4 | [models/codex/gpt-6.2-sol](models/codex/gpt-6.2-sol/README.md) |

Install and use: see the [repository README](../README.md#install).
