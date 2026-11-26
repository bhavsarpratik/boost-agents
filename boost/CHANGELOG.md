# Changelog: boost plugin

Plugin releases. Each model's review has its own changelog with scores under
`models/<harness>/<model-id>/CHANGELOG.md`. Any release asks Codex users to
approve the hook again, because Codex approves plugin hooks against the
plugin's exact contents.

## 1.0.2 (2026-11-26)

- Clearer skill description and app labels: what the skill does, then when
  to use it. Drops the leftover "owner" wording from the owner-mode days.

## 1.0.1 (2026-11-26)

- The skill now declares its display name, so the Codex app shows it as
  "Boost" instead of "Boost: Boost".

## 1.0.0 (2026-11-26)

- One plugin for all models, with a dispatcher hook that applies the review
  for the running model only.
- Codex `gpt-6.2-sol`: review v4.
- Shared `boost` skill; personal lessons live in `~/.agents/boost/lessons.md`.
- Controls: `BOOST_REVIEW=0`, `BOOST_DISABLE_MODELS`, `BOOST_MODEL_ALIASES`.
