![A golden signal doubles back through glass between two graphite modules, illustrating Boost’s review pass.](docs/assets/cover.webp)

# boost-agents

Tested, model-specific boosts for coding agents. Install one plugin and it
improves each model it supports, only when that model is running.

| Harness | Model ID | What you get |
|---|---|---|
| Codex CLI | `gpt-6.2-sol` | Replies that say what else the change touched, what it prevented, and where your premise was wrong. Ownership score 0.33 → 0.69 (Claude Opus 5.5: 0.80). [Details](boost/models/codex/gpt-6.2-sol/README.md) |

## Install

```sh
codex plugin marketplace add bhavsarpratik/boost-agents
codex plugin add boost@boost-agents
```

Then start `codex`, type `/hooks`, and approve the `boost` Stop hook.

The install is user-wide: every project and every new session gets it.
Restart sessions that were already open.

Needs Codex CLI 0.171 or later and `python3` 3.9 or later.

## Use

Work as usual. When a boosted model finishes a turn that used tools, Codex
shows "boost: reviewing before finishing" and the model takes one more pass
before replying. Other models and plain questions are left alone.

| To | Run |
|---|---|
| Force the skill into a prompt | mention `$boost` |
| Skip every review for one session | `BOOST_REVIEW=0 codex` |
| Skip one model's review | `BOOST_DISABLE_MODELS=gpt-6.2-sol codex` |
| Use a custom deployment name | `BOOST_MODEL_ALIASES="my-gpt62=gpt-6.2-sol" codex` |
| Check your setup | `python3 scripts/doctor.py` (from a clone) |
| Update | `codex plugin marketplace upgrade boost-agents`, then `codex plugin add boost@boost-agents`, then approve the hook again in `/hooks` |
| Remove | `codex plugin remove boost@boost-agents` |

Codex asks you to approve the hook again after every update. Until you do,
the skill works and the review is off.

## Learn more

- [How the plugin works](boost/README.md)
- [The study: what we measured and learned](reports/boost-gpt-6.2-sol.md)
- [Run the benchmark](bench/README.md)
- [Add a model or contribute](CONTRIBUTING.md)
