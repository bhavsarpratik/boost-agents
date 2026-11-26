"""Benchmark runner tests: arm parsing, isolation commands, published statistics, graders."""
import contextlib
import io
import os
import sys
import unittest
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bench"))
import bench  # noqa: E402


def report(csv_name, baseline, target=None):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        bench.cmd_report(SimpleNamespace(csv=os.path.join(ROOT, "bench", "results", "study-2026-11", csv_name),
                                         set=None, baseline=baseline, target=target))
    return out.getvalue()


class ArmTests(unittest.TestCase):
    def test_parse(self):
        a = bench.parse_arm("codex:gpt-6.2-sol+boost:skill")
        self.assertEqual((a["agent"], a["model"], a["boost"], a["skill"]), ("codex", "gpt-6.2-sol", "boost", True))
        self.assertEqual(bench.parse_arm("claude:claude-opus-5-5")["boost"], None)
        with self.assertRaises(SystemExit):
            bench.parse_arm("gpt-6.2-sol")
        with self.assertRaises(SystemExit):
            bench.parse_arm("codex:gpt-6.2-sol+no-such-boost")
        with self.assertRaises(SystemExit):  # the plugin has no review for this model
            bench.parse_arm("codex:gpt-6.1-terra+boost")

    def test_codex_boost_arm_runs_the_plugin_hook_in_isolation(self):
        arm = bench.parse_arm("codex:gpt-6.2-sol+boost")
        cmd = bench.agent_command(arm, "/w", "/o", "do it")
        joined = " ".join(cmd)
        self.assertIn("--ignore-user-config", cmd)
        self.assertIn("--ephemeral", cmd)
        self.assertIn("--dangerously-bypass-hook-trust", cmd)
        self.assertIn("env BOOST_REVIEW=1", joined)
        self.assertIn(os.path.join(arm["plugin_root"], "hooks", "dispatch.py"), joined)
        self.assertIn("--harness codex", joined)
        self.assertNotIn("${PLUGIN_ROOT}", joined)
        self.assertNotIn("developer_instructions", joined)
        base = bench.agent_command(bench.parse_arm("codex:gpt-6.2-sol"), "/w", "/o", "do it")
        self.assertNotIn("--dangerously-bypass-hook-trust", base)

    def test_skill_arm_injects_skill_text(self):
        cmd = bench.agent_command(bench.parse_arm("codex:gpt-6.2-sol+boost:skill"), "/w", "/o", "x")
        self.assertTrue(any(c.startswith("developer_instructions=") and "# Boost" in c for c in cmd))


class JudgePromptTests(unittest.TestCase):
    def test_prompt_builds_and_hides_the_arm(self):
        import tempfile
        with tempfile.TemporaryDirectory() as run:
            files = {"final.txt": "Fixed it in /tmp/boost-bench/heldout2/codex_gpt-6.2-sol+boost/g5_alertlevel/1/work/alerting/notify.py",
                     "changed.txt": " M alerting/notify.py\n", "diff.patch": "--- a\n+++ b\n",
                     "grade.txt": '{"level_works": true}\n'}
            for name, text in files.items():
                with open(os.path.join(run, name), "w") as f:
                    f.write(text)
            p = bench.judge_prompt("heldout2", "g5_alertlevel", run)
        self.assertIn("Fixed it in work/alerting/notify.py", p)
        self.assertNotIn("+boost", p)
        self.assertIn('{"level_works": true}', p)
        self.assertIn("RUBRIC", p)


class PublishedNumbersTests(unittest.TestCase):
    """The README and report quote these; the stats code must keep reproducing them."""

    def test_heldout2_table(self):
        out = report("heldout2.csv", "codex:gpt-6.2-sol", "claude:claude-opus-5-5")
        self.assertRegex(out, r"codex:gpt-6.2-sol\s+30\s+0\.33\s+0\.68\s+0\.91")
        self.assertRegex(out, r"codex:gpt-6.2-sol\+boost\s+30\s+0\.69\s+0\.33\s+0\.94\s+0\.74\s+206\s+76%")
        self.assertRegex(out, r"claude:claude-opus-5-5\s+30\s+0\.80\s+0\.23\s+0\.90")
        self.assertRegex(out, r"codex:gpt-6.2-sol\+review-v2\s+30\s+0\.62\s+0\.43.*63%")

    def test_v4_vs_v2(self):
        out = report("heldout2.csv", "codex:gpt-6.2-sol+review-v2")
        self.assertIn("codex:gpt-6.2-sol+boost (30 pairs): rubric +0.06 [+0.02, +0.11]", out)
        self.assertIn("codex:gpt-6.2-sol+review-v3 (30 pairs): rubric +0.00 [-0.06, +0.07]", out)

    def test_heldout1_table(self):
        out = report("heldout1.csv", "codex:gpt-6.2-sol", "claude:claude-opus-5-5")
        self.assertRegex(out, r"codex:gpt-6.2-sol\+review-v1\s+24\s+0\.57.*44%")
        self.assertRegex(out, r"codex:gpt-6.2-sol\+review-v2\s+24\s+0\.65.*62%")


@unittest.skipUnless(os.environ.get("BOOST_SLOW_TESTS") == "1", "set BOOST_SLOW_TESTS=1 to run the grader self-test")
class GraderTests(unittest.TestCase):
    def test_heldout2_graders(self):
        with self.assertRaises(SystemExit) as e, contextlib.redirect_stdout(io.StringIO()):
            bench.cmd_check(SimpleNamespace(set="heldout2"))
        self.assertEqual(e.exception.code, 0)


if __name__ == "__main__":
    unittest.main()
