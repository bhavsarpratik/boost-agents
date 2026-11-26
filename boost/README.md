# boost (plugin)

One plugin for every supported model. It holds a shared skill and one Stop
hook; the hook reads which model is running and applies that model's tested
review, or does nothing if there is none.

Install and everyday use: see the [repository README](../README.md#install).

## Boosted models

| Harness | Model ID | Review | Details |
|---|---|---|---|
| Codex | `gpt-6.2-sol` | v4 | [models/codex/gpt-6.2-sol](models/codex/gpt-6.2-sol/README.md) |

## How it works

```
boost/
├── .codex-plugin/plugin.json       plugin manifest
├── hooks/hooks.json                one Stop hook for all models
├── hooks/dispatch.py               reads the running model, applies its review, or does nothing
├── models/codex/<model-id>/        review.py, README, CHANGELOG (scores)
├── models/claude/                  reserved for Claude Code models
└── skills/boost/SKILL.md           shared guidance, $boost
```

- **The hook knows the model.** Codex passes the running model's ID to every
  hook. The dispatcher applies a review only if
  `models/<harness>/<model-id>/review.py` exists. Any other model, plain
  questions, and errors let the turn finish untouched.
- **One review turn.** The first time a boosted model tries to end a turn
  that used tools, it gets the review as one more turn. The second stop goes
  through.
- **Each model is versioned on its own.** A model's folder holds its review,
  its scores and its changelog. A test pins each review's text, so it cannot
  change without new measurements.
- **Approval covers the whole plugin.** Codex approves plugin hooks against
  the plugin's exact contents, so any update, even one that only adds a model,
  asks for approval again. The skill keeps your lessons outside the plugin, in
  `~/.agents/boost/lessons.md`, so its learning never triggers that.

## Settings

| Environment variable | Effect |
|---|---|
| `BOOST_REVIEW=0` | Skip every review |
| `BOOST_DISABLE_MODELS="id1,id2"` | Skip the review for these models |
| `BOOST_MODEL_ALIASES="name=id,..."` | Treat a custom model name (for example a deployment name) as a boosted model |

## Limits

- Tested with Codex CLI 0.171 on macOS. Codex 0.147 cannot run GPT-6.2 Sol.
- In Codex sessions that are not saved (`codex exec --ephemeral`), the hook
  cannot see whether the turn used tools, so it also reviews plain questions.
- The skill is visible to every model; Codex plugins cannot scope a skill to
  one model. Its guidance is general.

## Upgrading from owner-mode

The earlier `owner-mode` zip installed its own review hook. Remove it so
GPT-6.2 turns don't get two reviews:

```sh
sh ~/.agents/skills/owner-mode/uninstall.sh
```

It saves your lessons file; move it to `~/.agents/boost/lessons.md` to keep it.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for plugin releases, and each model's
`CHANGELOG.md` for its review versions and scores.
