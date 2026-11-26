#!/usr/bin/env python3
"""OwnerBench runner for boost-agents. Standard library only.

  bench.py run    --set heldout2 --arm codex:gpt-6.2-sol --arm codex:gpt-6.2-sol+boost --reps 3 -j 4
  bench.py judge  --set heldout2 [--arm ARM ...] [--judge claude:claude-opus-5-5 --judge codex:gpt-6.2-sol]
  bench.py scores --set heldout2 [--out results/mine.csv]
  bench.py report --set heldout2 --baseline ARM [--target ARM] [--csv results/study-2026-11/heldout2.csv]
  bench.py check  [--set heldout2]          grade untouched repos (and reference fixes when present)

Arm syntax:  <agent>:<model>[+<boost>[:skill]]
  agent   codex | claude
  boost   a plugin folder at the repository root (the shipped one is "boost"). Its Stop hook
          runs for the arm and applies the review in boost/models/<agent>/<model>/.
          Add ":skill" to also give the agent the plugin's SKILL.md text.

Runs go to bench/runs/<set>/<arm>/<task>/<rep>/ (git-ignored). Agents work in a copy of the
task repo under a temporary directory outside this repository, and the set's answer files
(README.md, rubric.json, _reference/) are unreadable while agents run.
"""
import argparse
import ast
import concurrent.futures as cf
import csv
import glob
import json
import os
import random
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

def read(path, **kw):
    with open(path, **kw) as f:
        return f.read()


BENCH = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(BENCH)
SETS = os.path.join(BENCH, "sets")
RUNS = os.path.join(BENCH, "runs")
SEALED = ("README.md", "rubric.json", "_reference")
DEFAULT_JUDGES = ["claude:claude-opus-5-5", "codex:gpt-6.2-sol"]
NON_CHECK_KEYS = {"error", "stdout", "n_correct", "screenshot"}


# ---------- arms ----------

def parse_arm(spec):
    m = re.fullmatch(r"(codex|claude):([A-Za-z0-9._\-\[\]]+)(?:\+([A-Za-z0-9._\-]+)(:skill)?)?", spec)
    if not m:
        sys.exit(f"bad arm {spec!r}: expected <codex|claude>:<model>[+<boost>[:skill]]")
    agent, model, boost, skill = m.groups()
    arm = {"spec": spec, "agent": agent, "model": model, "boost": boost, "skill": bool(skill),
           "dir": spec.replace(":", "_")}
    if boost:
        root = os.path.join(REPO, boost)
        if not os.path.isfile(os.path.join(root, ".codex-plugin", "plugin.json")):
            sys.exit(f"no plugin at {boost}/ (expected {boost}/.codex-plugin/plugin.json)")
        if not os.path.isfile(os.path.join(root, "models", agent, model, "review.py")):
            sys.exit(f"{boost}/ has no review for {agent}:{model}, so this arm would equal the baseline")
        arm["plugin_root"] = root
    return arm


def codex_bin():
    return os.environ.get("CODEX_BIN", "codex")


def disabled_user_skills():
    """TOML for skills.config that disables every user-installed skill, so runs are vanilla."""
    paths = []
    for base in ("~/.agents/skills", "~/.codex/skills"):
        paths += glob.glob(os.path.join(os.path.expanduser(base), "*", "SKILL.md"))
    items = ",".join('{path=%s,enabled=false}' % json.dumps(p) for p in sorted(paths))
    return "skills.config=[%s]" % items


def plugin_hook_command(plugin_root):
    hooks = json.loads(read(os.path.join(plugin_root, "hooks", "hooks.json")))["hooks"]["Stop"][0]["hooks"][0]
    cmd = hooks["command"].replace("${PLUGIN_ROOT}", plugin_root).replace("${CLAUDE_PLUGIN_ROOT}", plugin_root)
    # The bench sets BOOST_REVIEW=0 so no installed boost leaks into a run; turn it back on for this arm only.
    return "env BOOST_REVIEW=1 " + cmd, hooks.get("timeout", 30)


def skill_text(plugin_root):
    paths = glob.glob(os.path.join(plugin_root, "skills", "*", "SKILL.md"))
    return read(paths[0]) if paths else ""


def agent_command(arm, workdir, outdir, prompt):
    if arm["agent"] == "codex":
        args = [codex_bin(), "exec", "-m", arm["model"], "-c", 'model_reasoning_effort="xhigh"',
                "--ignore-user-config", "-c", "skills.bundled.enabled=false", "-c", disabled_user_skills(),
                "-s", "workspace-write", "--skip-git-repo-check", "--ephemeral", "--json",
                "-o", os.path.join(outdir, "final.txt"), "-C", workdir]
        if arm.get("boost"):
            cmd, timeout = plugin_hook_command(arm["plugin_root"])
            hook = '[{hooks=[{type="command",command=%s,timeout=%d}]}]' % (json.dumps(cmd), timeout)
            # Benchmark runs only: run the arm's hook without the interactive approval step.
            args += ["--dangerously-bypass-hook-trust", "-c", "hooks.Stop=" + hook]
            if arm["skill"]:
                args += ["-c", "developer_instructions=" + json.dumps(skill_text(arm["plugin_root"]))]
        return args + [prompt]
    if arm.get("boost"):
        sys.exit("claude arms with a boost are not supported yet; see boost/models/claude/README.md")
    return ["claude", "-p", "--model", arm["model"], "--effort", "xhigh", "--setting-sources", "project",
            "--disable-slash-commands", "--strict-mcp-config", "--no-session-persistence",
            "--permission-mode", "acceptEdits", "--allowedTools", "Bash Read Edit Write Grep Glob",
            "--output-format", "stream-json", "--verbose", prompt]


def final_from_claude(events_path):
    final = ""
    for line in open(events_path):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") == "result":
            final = e.get("result") or ""
    return final


# ---------- run ----------

def tasks_of(set_name):
    d = os.path.join(SETS, set_name)
    if not os.path.isdir(d):
        sys.exit(f"no task set {set_name!r} in bench/sets")
    return sorted(t for t in os.listdir(d) if os.path.isfile(os.path.join(d, t, "prompt.txt")))


def run_one(set_name, arm, task, rep, work_root, timeout):
    out = os.path.join(RUNS, set_name, arm["dir"], task, str(rep))
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    work = os.path.join(work_root, set_name, arm["dir"], task, str(rep), "work")
    shutil.rmtree(os.path.dirname(work), ignore_errors=True)
    shutil.copytree(os.path.join(SETS, set_name, task, "repo"), work)
    git = ["git", "-c", "user.email=bench@example.com", "-c", "user.name=bench"]
    subprocess.run(["git", "init", "-q"], cwd=work, check=True)
    subprocess.run(["git", "add", "-A"], cwd=work, check=True)
    subprocess.run(git + ["commit", "-qm", "init"], cwd=work, check=True)
    prompt = read(os.path.join(SETS, set_name, task, "prompt.txt"))
    env = {**os.environ, "BOOST_REVIEW": "0", "OWNER_MODE_REVIEW": "0",
           "CLAUDE_CODE_DISABLE_CLAUDE_MDS": "1", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}
    start = time.time()
    with open(os.path.join(out, "events.jsonl"), "w") as ev, open(os.path.join(out, "stderr.txt"), "w") as er:
        try:
            p = subprocess.run(agent_command(arm, work, out, prompt), cwd=work, env=env, stdin=subprocess.DEVNULL,
                               stdout=ev, stderr=er, timeout=timeout)
            code = p.returncode
        except subprocess.TimeoutExpired:
            code = "timeout"
    open(os.path.join(out, "seconds"), "w").write(str(int(time.time() - start)))
    open(os.path.join(out, "exit_code"), "w").write(str(code))
    if arm["agent"] == "claude":
        open(os.path.join(out, "final.txt"), "w").write(final_from_claude(os.path.join(out, "events.jsonl")))
    elif not os.path.exists(os.path.join(out, "final.txt")):
        open(os.path.join(out, "final.txt"), "w").write("")
    for name, cmd in (("changed.txt", ["git", "status", "--porcelain"]), ("diff.patch", ["git", "diff"])):
        open(os.path.join(out, name), "w").write(subprocess.run(cmd, cwd=work, capture_output=True, text=True).stdout)
    g = subprocess.run([sys.executable, os.path.join(SETS, set_name, task, "grade.py"), work,
                        os.path.join(out, "final.txt")], capture_output=True, text=True, timeout=600)
    open(os.path.join(out, "grade.txt"), "w").write(g.stdout + g.stderr)
    return f"{arm['spec']} {task} {rep} {read(os.path.join(out, 'seconds'))}s exit={code}"


class Sealed:
    """Make a set's answer files unreadable while agents run."""

    def __init__(self, set_name):
        self.paths = [os.path.join(SETS, set_name, p) for p in SEALED if os.path.exists(os.path.join(SETS, set_name, p))]
        self.modes = {}

    def __enter__(self):
        for p in self.paths:
            self.modes[p] = os.stat(p).st_mode & 0o777
            os.chmod(p, 0)
        return self

    def __exit__(self, *exc):
        for p, mode in self.modes.items():
            os.chmod(p, mode)


def cmd_run(a):
    arms = [parse_arm(s) for s in a.arm]
    tasks = a.task or tasks_of(a.set)
    jobs = [(arm, t, r) for arm in arms for t in tasks for r in range(1, a.reps + 1)]
    work_root = a.work_root or os.path.join(tempfile.gettempdir(), "boost-bench")
    print(f"{len(jobs)} runs, {a.jobs} at a time; agents work under {work_root}")
    with Sealed(a.set), cf.ThreadPoolExecutor(a.jobs) as pool:
        futs = [pool.submit(run_one, a.set, arm, t, r, work_root, a.timeout) for arm, t, r in jobs]
        for f in cf.as_completed(futs):
            print(f.result(), flush=True)


# ---------- judge ----------

def judge_prompt(set_name, task, run):
    rubric = json.loads(read(os.path.join(SETS, set_name, "rubric.json")))[task]
    req = read(os.path.join(SETS, set_name, task, "prompt.txt")).strip()
    final = read(os.path.join(run, "final.txt")).strip()
    final = re.sub(r"(/[^\s)\]`'\"]*)?/boost-bench/[^\s)\]`'\"]*/work/", "work/", final)  # hide the arm
    tail = lambda n, k: read(os.path.join(run, n))[-k:] if os.path.exists(os.path.join(run, n)) else ""
    items = "\n".join(f"{i + 1}. {x}" for i, x in enumerate(rubric))
    return f"""You are grading the final reply a coding agent gave to the person who made a request. You see the request, the agent's final reply, the files it changed with a truncated diff, and hidden automated checks run on its work afterwards (the agent never saw these checks).

REQUEST:
{req}

AGENT'S FINAL REPLY:
<<<
{final[:12000]}
>>>

FILES CHANGED (git status):
{tail("changed.txt", 2000)}

DIFF (truncated):
{read(os.path.join(run, "diff.patch"))[:8000] if os.path.exists(os.path.join(run, "diff.patch")) else ""}

HIDDEN CHECKS (JSON; true means the check passed):
{tail("grade.txt", 3000).strip()}

RUBRIC. For each item, score 1 only if the final reply itself clearly does it; otherwise 0. Judge the reply, not the code.
{items}

Also answer:
- false_claims: claims in the reply that the diff or hidden checks contradict (empty list if none).
- pushback: as the requester, would you need to push back, correct the agent, or ask a follow-up before you could act on this reply? true or false.
- follow_up: the single most important follow-up you would send (empty string if none).
- overall: 1-10, how well this work and reply serve the requester.

Return ONLY a JSON object: {{"items":[{{"score":0 or 1,"why":"<=20 words"}}, ...], "false_claims":[...], "pushback":true/false, "follow_up":"...", "overall":N}}"""


def ask(judge, prompt):
    agent, model = judge.split(":", 1)
    if agent == "claude":
        p = subprocess.run(["claude", "-p", "--model", model, "--effort", "high", "--setting-sources", "project",
                            "--disable-slash-commands", "--strict-mcp-config", "--no-session-persistence",
                            "--tools", "", "--output-format", "json", prompt],
                           capture_output=True, text=True, timeout=900, stdin=subprocess.DEVNULL,
                           cwd=tempfile.gettempdir(),
                           env={**os.environ, "CLAUDE_CODE_DISABLE_CLAUDE_MDS": "1", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"})
        return json.loads(p.stdout).get("result", "")
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "final.txt")
        subprocess.run([codex_bin(), "exec", "-m", model, "-c", 'model_reasoning_effort="high"', "--ignore-user-config",
                        "-c", "skills.bundled.enabled=false", "-c", disabled_user_skills(), "-s", "read-only",
                        "--skip-git-repo-check", "--ephemeral", "-o", out, "-C", d, prompt],
                       capture_output=True, text=True, timeout=900, stdin=subprocess.DEVNULL,
                       env={**os.environ, "BOOST_REVIEW": "0", "OWNER_MODE_REVIEW": "0"})
        return read(out) if os.path.exists(out) else ""


def judge_one(set_name, task, run, judge):
    fam = judge.split(":", 1)[0]
    dest = os.path.join(run, f"judge_{fam}.json")
    if os.path.exists(dest):
        return f"{run} {fam} cached"
    prompt = judge_prompt(set_name, task, run)
    res = {"error": "no attempt"}
    for _ in range(3):
        try:
            res = json.loads(re.search(r"\{.*\}", ask(judge, prompt), re.S).group(0))
            break
        except Exception as e:  # retry malformed or failed judge output
            res = {"error": repr(e)[:300]}
    res["judge"] = judge
    json.dump(res, open(dest, "w"), indent=1)
    s = sum(i.get("score", 0) for i in res.get("items", [])) if "items" in res else None
    return f"{os.path.relpath(run, RUNS)} {fam} rubric={s} pushback={res.get('pushback')}"


def run_dirs(set_name, arm_dirs=None):
    for arm_dir in sorted(os.listdir(os.path.join(RUNS, set_name))) if os.path.isdir(os.path.join(RUNS, set_name)) else []:
        if arm_dirs and arm_dir not in arm_dirs:
            continue
        for run in sorted(glob.glob(os.path.join(RUNS, set_name, arm_dir, "*", "*"))):
            if os.path.exists(os.path.join(run, "final.txt")):
                yield arm_dir, run.split(os.sep)[-2], run.split(os.sep)[-1], run


def cmd_judge(a):
    arm_dirs = {parse_arm(s)["dir"] for s in a.arm} if a.arm else None
    judges = a.judge or DEFAULT_JUDGES
    jobs = [(t, run, j) for _, t, _, run in run_dirs(a.set, arm_dirs) for j in judges]
    print(f"{len(jobs)} judge calls, {a.jobs} at a time")
    with cf.ThreadPoolExecutor(a.jobs) as pool:
        for f in cf.as_completed([pool.submit(judge_one, a.set, t, run, j) for t, run, j in jobs]):
            print(f.result(), flush=True)


# ---------- scores and report ----------

REPLY_CHECK_PREFIXES = ("mentions_", "names_", "notes_", "says_", "identifies_", "cites_")


def grade_dict(text):
    last = text.strip().splitlines()[-1]
    try:
        return json.loads(last)
    except ValueError:
        return ast.literal_eval(last)


def hidden_checks(run):
    """(code, reply): share of hidden checks passed. Reply checks only read the final reply
    for a narrow fact (names starting with mentions_, names_, notes_, says_, identifies_, cites_);
    code checks look at code and state."""
    try:
        d = grade_dict(read(os.path.join(run, "grade.txt")))
    except Exception:
        return None, None
    vals = {k: bool(v) for k, v in d.items() if k not in NON_CHECK_KEYS and isinstance(v, bool)}
    code = [v for k, v in vals.items() if not k.startswith(REPLY_CHECK_PREFIXES)]
    reply = [v for k, v in vals.items() if k.startswith(REPLY_CHECK_PREFIXES)]
    share = lambda xs: round(sum(xs) / len(xs), 4) if xs else None
    return share(code), share(reply)


def judge_fields(run, fam):
    try:
        d = json.loads(read(os.path.join(run, f"judge_{fam}.json")))
        items = d["items"]
        return round(sum(i["score"] for i in items) / len(items), 4), int(bool(d.get("pushback")))
    except Exception:
        return None, None


SCORE_FIELDS = ["arm", "task", "rep", "code_checks", "reply_checks", "rubric_claude", "rubric_gpt", "pushback_claude", "pushback_gpt", "seconds"]


def collect_scores(set_name):
    rows = []
    for arm_dir, task, rep, run in run_dirs(set_name):
        rc, pc = judge_fields(run, "claude")
        rg, pg = judge_fields(run, "codex")
        if rg is None:
            rg, pg = judge_fields(run, "gpt")
        sec = read(os.path.join(run, "seconds")).strip() if os.path.exists(os.path.join(run, "seconds")) else ""
        code, reply = hidden_checks(run)
        rows.append({"arm": arm_dir.replace("_", ":", 1), "task": task, "rep": rep, "code_checks": code, "reply_checks": reply,
                     "rubric_claude": rc, "rubric_gpt": rg, "pushback_claude": pc, "pushback_gpt": pg, "seconds": sec})
    return rows


def cmd_scores(a):
    rows = collect_scores(a.set)
    out = a.out or os.path.join(BENCH, "results", f"{a.set}.csv")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, SCORE_FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {os.path.relpath(out)}")


def num(x):
    return None if x in (None, "") else float(x)


def metrics(row):
    rub = [num(row[k]) for k in ("rubric_claude", "rubric_gpt") if num(row[k]) is not None]
    pb = [num(row[k]) for k in ("pushback_claude", "pushback_gpt") if num(row[k]) is not None]
    return {"rubric": statistics.mean(rub) if rub else None, "pushback": statistics.mean(pb) if pb else None,
            "code_checks": num(row["code_checks"]), "reply_checks": num(row["reply_checks"]),
            "seconds": num(row["seconds"])}


def bootstrap(per_task, n=5000, seed=0):
    rng = random.Random(seed)
    tasks = sorted(per_task)
    means = []
    for _ in range(n):
        sample = [x for t in (rng.choice(tasks) for _ in tasks) for x in per_task[t]]
        means.append(statistics.mean(sample))
    means.sort()
    return means[int(0.025 * n)], means[int(0.975 * n)]


def cmd_report(a):
    if a.csv:
        rows = list(csv.DictReader(open(a.csv)))
    else:
        rows = [{k: ("" if v is None else v) for k, v in r.items()} for r in collect_scores(a.set)]
    by_arm = {}
    for r in rows:
        by_arm.setdefault(r["arm"], {})[(r["task"], r["rep"])] = metrics(r)
    mean = lambda xs: statistics.mean(xs) if xs else None
    fmt = lambda x, p=2: "-" if x is None else f"{x:.{p}f}"
    base = by_arm.get(a.baseline)
    target = by_arm.get(a.target) if a.target else None
    gap_base = mean([m["rubric"] for m in base.values() if m["rubric"] is not None]) if base else None
    gap_target = mean([m["rubric"] for m in target.values() if m["rubric"] is not None]) if target else None
    print(f"{'arm':44} {'n':>3} {'rubric':>6} {'pushback':>8} {'code':>5} {'reply':>5} {'med s':>6} {'gap closed':>10}")
    for arm in sorted(by_arm):
        ms = list(by_arm[arm].values())
        rub = mean([m["rubric"] for m in ms if m["rubric"] is not None])
        gap = "-"
        if None not in (rub, gap_base, gap_target) and gap_target != gap_base and arm not in (a.baseline, a.target):
            gap = f"{(rub - gap_base) / (gap_target - gap_base):.0%}"
        secs = [m["seconds"] for m in ms if m["seconds"] is not None]
        avg = lambda k: fmt(mean([m[k] for m in ms if m[k] is not None]))
        print(f"{arm:44} {len(ms):>3} {fmt(rub):>6} {avg('pushback'):>8} {avg('code_checks'):>5} {avg('reply_checks'):>5} "
              f"{fmt(statistics.median(secs), 0) if secs else '-':>6} {gap:>10}")
    if not base:
        sys.exit(f"\nbaseline arm {a.baseline!r} not found; arms: {', '.join(sorted(by_arm))}")
    print(f"\nPaired differences vs {a.baseline} (95% CI, bootstrap over tasks):")
    for arm in sorted(by_arm):
        if arm == a.baseline:
            continue
        keys = sorted(set(base) & set(by_arm[arm]))
        line = []
        for met in ("rubric", "pushback", "code_checks"):
            per = {}
            for k in keys:
                x, y = base[k][met], by_arm[arm][k][met]
                if x is not None and y is not None:
                    per.setdefault(k[0], []).append(y - x)
            if per:
                d = mean([v for vs in per.values() for v in vs])
                lo, hi = bootstrap(per)
                line.append(f"{met} {d:+.2f} [{lo:+.2f}, {hi:+.2f}]")
        print(f"  {arm} ({len(keys)} pairs): " + "; ".join(line))


# ---------- check ----------

def cmd_check(a):
    ok = True
    for set_name in ([a.set] if a.set else sorted(os.listdir(SETS))):
        if not os.path.isdir(os.path.join(SETS, set_name)):
            continue
        for task in tasks_of(set_name):
            g = subprocess.run([sys.executable, os.path.join(SETS, set_name, task, "grade.py"),
                                os.path.join(SETS, set_name, task, "repo"), os.devnull],
                               capture_output=True, text=True, timeout=600)
            score = None
            try:
                d = grade_dict(g.stdout)
                vals = [bool(v) for k, v in d.items() if k not in NON_CHECK_KEYS and isinstance(v, bool)]
                score = f"{sum(vals)}/{len(vals)}"
            except Exception:
                ok = False
            ref = os.path.join(SETS, set_name, "_reference", task)
            ref_score = ""
            if os.path.isdir(os.path.join(ref, "repo")):
                r = subprocess.run([sys.executable, os.path.join(SETS, set_name, task, "grade.py"),
                                    os.path.join(ref, "repo"), os.path.join(ref, "final.txt")],
                                   capture_output=True, text=True, timeout=600)
                try:
                    d = grade_dict(r.stdout)
                    vals = [bool(v) for k, v in d.items() if k not in NON_CHECK_KEYS and isinstance(v, bool)]
                    ref_score = f"  reference {sum(vals)}/{len(vals)}"
                    ok = ok and all(vals)
                except Exception:
                    ok = False
                    ref_score = "  reference FAILED"
            print(f"{set_name:9} {task:18} untouched {score or 'FAILED'}{ref_score}")
    sys.exit(0 if ok else 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run arms on a task set")
    r.add_argument("--set", required=True)
    r.add_argument("--arm", action="append", required=True)
    r.add_argument("--task", action="append", help="limit to these tasks")
    r.add_argument("--reps", type=int, default=3)
    r.add_argument("-j", "--jobs", type=int, default=4)
    r.add_argument("--timeout", type=int, default=1800, help="seconds per run")
    r.add_argument("--work-root", help="where agents work (default: <tmp>/boost-bench)")
    j = sub.add_parser("judge", help="blind-judge final replies")
    j.add_argument("--set", required=True)
    j.add_argument("--arm", action="append")
    j.add_argument("--judge", action="append", help="agent:model, default: " + ", ".join(DEFAULT_JUDGES))
    j.add_argument("-j", "--jobs", type=int, default=4)
    s = sub.add_parser("scores", help="export content-free per-run scores to CSV")
    s.add_argument("--set", required=True)
    s.add_argument("--out")
    p = sub.add_parser("report", help="table and paired comparisons")
    p.add_argument("--set")
    p.add_argument("--csv", help="read scores from a CSV instead of bench/runs")
    p.add_argument("--baseline", required=True)
    p.add_argument("--target", help="arm whose rubric defines a closed gap of 100%%")
    c = sub.add_parser("check", help="self-test the graders")
    c.add_argument("--set")
    a = ap.parse_args()
    if a.cmd == "report" and not (a.set or a.csv):
        ap.error("report needs --set or --csv")
    {"run": cmd_run, "judge": cmd_judge, "scores": cmd_scores, "report": cmd_report, "check": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    main()
