# Claude Code models

Reserved. No Claude boost ships yet: on the GPT-6.2 study's tasks, Claude
Opus 5.5 already did what the review asks for, and the review made no
measurable difference to it.

Before adding one, confirm how a Claude Code hook can tell which model is
running (Codex passes a `model` field on every hook event; Claude Code may
need to read it from the session transcript). A boost that cannot tell must
not ship, because it would change every model's behavior. Claude support also
needs a `.claude-plugin/plugin.json` whose hooks file calls
`dispatch.py --harness claude`. See [docs/adding-a-boost.md](../../../docs/adding-a-boost.md).
