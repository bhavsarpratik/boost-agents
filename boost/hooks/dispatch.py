#!/usr/bin/env python3
"""Boost review hook (Stop event). One hook for every model the plugin supports.

Codex sends each hook a JSON event that includes the running model's ID. This
script looks for models/<harness>/<model-id>/review.py in the plugin. If one
exists, the first time the agent tries to end a turn in which it used tools,
it gets one more turn with that model's review. The second stop goes through.
For any other model, or a plain question, it does nothing.

  BOOST_REVIEW=0 codex                          skip every review for one session
  BOOST_DISABLE_MODELS="gpt-6.2-sol"            skip the review for these models
  BOOST_MODEL_ALIASES="my-deploy=gpt-6.2-sol"   treat a custom model name as a supported one

Standard library only, Python 3.9+. Never fails the agent's turn: any error
lets the stop through.
"""
import importlib.util
import json
import os
import re
import sys

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL_ITEMS = {"function_call", "custom_tool_call", "local_shell_call", "web_search_call", "tool_search_call"}
MODEL_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._\-]*$")


def env_list(name):
    return [x.strip() for x in os.environ.get(name, "").split(",") if x.strip()]


def resolve_model(model):
    """The supported model ID this event's model maps to, after aliases, or None."""
    aliases = dict(x.split("=", 1) for x in env_list("BOOST_MODEL_ALIASES") if "=" in x)
    model = aliases.get(model, model)
    return model if isinstance(model, str) and MODEL_ID.match(model) else None


def supported_models(harness):
    base = os.path.join(PLUGIN_ROOT, "models", harness)
    if not os.path.isdir(base):
        return []
    return sorted(m for m in os.listdir(base) if os.path.isfile(os.path.join(base, m, "review.py")))


def load_review(harness, model):
    """The REVIEW text for this model, or None. Only exact folder names are loaded."""
    if model not in supported_models(harness):
        return None
    path = os.path.join(PLUGIN_ROOT, "models", harness, model, "review.py")
    spec = importlib.util.spec_from_file_location("boost_review_" + re.sub(r"\W", "_", model), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.REVIEW if getattr(mod, "MODEL_ID", None) == model else None


def turn_used_tools(transcript_path):
    """True if the current turn (after the last user message) called a tool.
    Unknown (no transcript, as in sessions that are not saved) counts as True."""
    if not transcript_path or not os.path.exists(transcript_path):
        return True
    used = False
    try:
        with open(transcript_path) as f:
            for line in f:
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                if e.get("type") != "response_item":
                    continue
                p = e.get("payload") or {}
                if p.get("type") == "message" and p.get("role") == "user":
                    used = False
                elif p.get("type") in TOOL_ITEMS:
                    used = True
    except OSError:
        return True
    return used


def decide(event, harness="codex"):
    """The hook's stdout payload for one Stop event, or None to let the stop through."""
    if os.environ.get("BOOST_REVIEW", "1") == "0" or event.get("stop_hook_active"):
        return None
    model = resolve_model(event.get("model"))
    if not model or model in env_list("BOOST_DISABLE_MODELS"):
        return None
    review = load_review(harness, model)
    if not review or not turn_used_tools(event.get("transcript_path")):
        return None
    return {"decision": "block", "reason": review}


def main(argv):
    harness = argv[argv.index("--harness") + 1] if "--harness" in argv[:-1] else "codex"
    try:
        out = decide(json.load(sys.stdin), harness)
    except Exception:
        return 0
    if out:
        print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
