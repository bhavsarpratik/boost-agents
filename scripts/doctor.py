#!/usr/bin/env python3
"""Check this machine's boost setup for Codex. Read-only; standard library only.

usage: python3 scripts/doctor.py

Reports the Codex CLI version, the marketplace, whether the boost plugin is
installed and its hook approved, which models are boosted, whether your default
model is one of them, and leftovers from the older owner-mode package.
"""
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(ROOT, "boost")
MARKET = "boost-agents"
PLUGIN_ID = f"boost@{MARKET}"
TESTED_CODEX = (0, 171)
CODEX_HOME = os.environ.get("CODEX_HOME", os.path.expanduser("~/.codex"))
BUNDLED = ["/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex",
           "/Applications/Codex.app/Contents/Resources/codex"]

problems = 0


def say(ok, msg, fix=None):
    global problems
    print(f"[{ {True: 'ok  ', False: 'FIX ', None: 'info'}[ok] }] {msg}")
    if fix:
        print(f"       -> {fix}")
    if ok is False:
        problems += 1


def read(path):
    with open(path) as f:
        return f.read()


def boosted_models(harness="codex"):
    base = os.path.join(PLUGIN, "models", harness)
    return sorted(m for m in os.listdir(base) if os.path.isfile(os.path.join(base, m, "review.py"))) if os.path.isdir(base) else []


def codex_versions():
    seen = []
    for path in [shutil.which("codex")] + BUNDLED:
        if not path or not os.path.exists(path) or path in [p for p, _ in seen]:
            continue
        try:
            text = subprocess.run([path, "--version"], capture_output=True, text=True, timeout=20).stdout
            v = re.search(r"(\d+)\.(\d+)\.(\d+)", text)
            seen.append((path, tuple(int(x) for x in v.groups()) if v else None))
        except Exception:
            seen.append((path, None))
    return seen


def toml_section(text, header):
    """Body of one [header] section, or None (enough TOML for the keys this script reads)."""
    m = re.search(r"^\[" + re.escape(header) + r"\]\s*$(.*?)(?=^\[|\Z)", text, re.M | re.S)
    return m.group(1) if m else None


def main():
    print("boost doctor\n")
    versions = codex_versions()
    if not versions:
        say(False, "Codex CLI not found", "install Codex CLI 0.171 or later")
    for path, v in versions:
        where = "on PATH" if path == shutil.which("codex") else "bundled"
        if v is None:
            say(False, f"Codex {where} at {path}: version unknown")
        elif v[:2] >= TESTED_CODEX:
            say(True, f"Codex {'.'.join(map(str, v))} {where}")
        else:
            say(False, f"Codex {'.'.join(map(str, v))} {where} is older than the tested 0.171",
                "update it (`codex update`) or use the newer one; older versions may not run current models")
    say(sys.version_info >= (3, 9), f"python3 {sys.version.split()[0]} (the hook needs 3.9+)")

    cfg_path = os.path.join(CODEX_HOME, "config.toml")
    cfg = read(cfg_path) if os.path.exists(cfg_path) else ""
    if toml_section(cfg, f"marketplaces.{MARKET}") is not None:
        say(True, f"marketplace '{MARKET}' configured")
    else:
        say(False, f"marketplace '{MARKET}' not configured", f"codex plugin marketplace add bhavsarpratik/{MARKET}")

    version = json.loads(read(os.path.join(PLUGIN, ".codex-plugin", "plugin.json")))["version"]
    models = boosted_models()
    section = toml_section(cfg, f'plugins."{PLUGIN_ID}"')
    installed = section is not None and not re.search(r"^enabled\s*=\s*false", section, re.M)
    if section is None:
        say(False, "boost plugin not installed", f"codex plugin add {PLUGIN_ID}")
    elif not installed:
        say(False, "boost plugin installed but disabled", f"enable it in Codex, or `codex plugin add {PLUGIN_ID}`")
    else:
        say(True, f"boost plugin installed (this checkout is {version}; boosts {', '.join(models)})")
        state = re.search(r'^\[hooks\.state\."' + re.escape(PLUGIN_ID) + r':[^"]*"\]\s*$(.*?)(?=^\[|\Z)', cfg, re.M | re.S)
        if state and re.search(r"^enabled\s*=\s*false", state.group(1), re.M):
            say(False, "boost review hook is turned off", "start codex, type /hooks, and turn it on")
        elif state and "trusted_hash" in state.group(1):
            say(True, "boost review hook approved (Codex asks again after each update)")
        else:
            say(False, "boost review hook not approved yet, so only the skill is active",
                "start codex, type /hooks, and approve the boost Stop hook")

    top_level = re.split(r"^\[", cfg, maxsplit=1, flags=re.M)[0]
    default = re.search(r'^model\s*=\s*"([^"]+)"', top_level, re.M)
    if default:
        m = default.group(1)
        if m in models:
            say(True if installed else None, f"default model {m} has a boost" + ("" if installed else " (install the plugin to use it)"))
        else:
            say(None, f"default model {m} has no boost yet; boosted models: {', '.join(models)}")
    disabled = [x.strip() for x in os.environ.get("BOOST_DISABLE_MODELS", "").split(",") if x.strip()]
    if disabled:
        say(None, f"BOOST_DISABLE_MODELS turns off: {', '.join(disabled)}")

    lessons = os.path.expanduser("~/.agents/boost/lessons.md")
    say(None, "lessons file " + ("present" if os.path.exists(lessons) else "not created yet (the skill creates it on first use)")
        + f": {lessons}")

    hooks_json = os.path.join(CODEX_HOME, "hooks.json")
    if os.path.exists(hooks_json) and "owner-mode/hooks/stop_review.py" in read(hooks_json):
        say(False, "the older owner-mode review hook is still registered, so GPT-6.2 turns would get two reviews",
            "sh ~/.agents/skills/owner-mode/uninstall.sh")

    print("\nAll good." if problems == 0 else f"\n{problems} thing(s) to fix.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
