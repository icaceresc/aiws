"""Tests for tools/token_meter.py on synthetic transcripts (no real session is read)."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import token_meter as tm  # noqa: E402


def assistant(mid: str, model: str, usage: dict, stamp: str, side: bool = False, cwd: str = "C:/w/task") -> dict:
    return {"type": "assistant", "timestamp": stamp, "cwd": cwd, "gitBranch": "feat/x", "isSidechain": side,
            "sessionId": "s", "message": {"id": mid, "model": model, "usage": usage, "content": [{"type": "text",
                                                                                                 "text": "secret prose"}]}}


USAGE = {"input_tokens": 10, "cache_creation_input_tokens": 1000, "cache_read_input_tokens": 5000, "output_tokens": 50,
         "cache_creation": {"ephemeral_5m_input_tokens": 600, "ephemeral_1h_input_tokens": 400}}


class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.claude = self.root / "projects"
        project = self.claude / "C--w-task"
        (project / "sess-1" / "subagents").mkdir(parents=True)
        prompt = {"type": "user", "timestamp": "2026-11-27T10:00:00Z", "cwd": "C:/w/task", "gitBranch": "feat/x",
                  "message": {"role": "user", "content": "TASK... Your task ID is: task_abc123def456\n"
                                                         "... --task-id task_abc123def456 --dispatch-id ctx_0011aabbccdd"}}
        lines = [prompt,
                 assistant("m1", "claude-opus-5-5", USAGE, "2026-11-27T10:00:05Z"),
                 assistant("m1", "claude-opus-5-5", USAGE, "2026-11-27T10:00:06Z"),  # same message, second block
                 assistant("m2", "claude-opus-5-5", dict(USAGE, cache_creation=None, cache_creation_input_tokens=100),
                           "2026-11-27T10:05:00Z"),
                 assistant("m3", "claude-haiku-5-5", USAGE, "2026-11-27T10:06:00Z", side=True),  # old inline sidechain
                 assistant("m4", "<synthetic>", USAGE, "2026-11-27T10:07:00Z")]
        (project / "sess-1.jsonl").write_text("\n".join(json.dumps(x) for x in lines) + "\n{not json\n",
                                             encoding="utf-8")
        sub = [assistant("s1", "claude-sonnet-5-5", USAGE, "2026-11-27T10:02:00Z", side=True)]
        (project / "sess-1" / "subagents" / "agent-a1.jsonl").write_text(json.dumps(sub[0]) + "\n", encoding="utf-8")
        other = [assistant("o1", "claude-sonnet-5-5", USAGE, "2026-11-20T09:00:00Z", cwd="C:/elsewhere")]
        (self.claude / "C--elsewhere").mkdir()
        (self.claude / "C--elsewhere" / "sess-2.jsonl").write_text(json.dumps(other[0]) + "\n", encoding="utf-8")
        self.codex = self.root / "codex" / "sessions"
        day = self.codex / "2026" / "11" / "27"
        day.mkdir(parents=True)
        rollout = [
            {"timestamp": "2026-11-27T11:00:00Z", "type": "session_meta",
             "payload": {"id": "cx-1", "cwd": "C:/w/task", "git": {"branch": "feat/x"}}},
            {"timestamp": "2026-11-27T11:00:01Z", "type": "response_item",
             "payload": {"type": "message", "role": "user", "content": [
                 {"type": "input_text", "text": "Your task ID is: task_abc123def456 --dispatch-id ctx_99"}]}},
            {"timestamp": "2026-11-27T11:00:02Z", "type": "turn_context", "payload": {"model": "gpt-6-luna"}},
            {"timestamp": "2026-11-27T11:00:03Z", "type": "event_msg", "payload": {"type": "token_count", "info": None}},
            {"timestamp": "2026-11-27T11:00:04Z", "type": "event_msg", "payload": {"type": "token_count", "info": {
                "total_token_usage": {"input_tokens": 900, "cached_input_tokens": 600, "output_tokens": 40,
                                      "reasoning_output_tokens": 10, "total_tokens": 940}}}},
            {"timestamp": "2026-11-27T11:01:00Z", "type": "event_msg", "payload": {"type": "token_count", "info": {
                "total_token_usage": {"input_tokens": 2000, "cached_input_tokens": 1500, "output_tokens": 70,
                                      "reasoning_output_tokens": 20, "total_tokens": 2070}}}},
        ]
        (day / "rollout-2026-11-27T11-00-00-cx-1.jsonl").write_text("\n".join(json.dumps(x) for x in rollout) + "\n",
                                                                    encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *args: str) -> tuple[str, dict]:
        out = self.root / f"out-{len(args)}.json"
        done = subprocess.run([sys.executable, "-B", str(HERE / "token_meter.py"), *args, "--claude-dir",
                               str(self.claude), "--codex-dir", str(self.codex), "--json", str(out)],
                              capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout, json.loads(out.read_text(encoding="utf-8"))


class Claude(Fixture):
    def test_dedupe_subagents_sidechain_and_synthetic(self):
        [s] = [x for x in tm.claude_sessions(self.claude) if x.session == "sess-1"]
        self.assertEqual(s.main.calls, 2)  # m1 once, m2; m3 is a sidechain, m4 synthetic
        self.assertEqual(s.sub.calls, 2)  # inline sidechain m3 + subagent file s1
        self.assertEqual(s.subagents, 1)
        self.assertEqual((s.main.input, s.main.cache_write_5m, s.main.cache_write_1h, s.main.cache_read, s.main.output),
                         (20, 600 + 100, 400, 10000, 100))
        self.assertEqual((s.task, s.dispatch, s.cwd, s.branch), ("task_abc123def456", "ctx_0011aabbccdd", "C:/w/task",
                                                                 "feat/x"))
        self.assertEqual(s.models, {"claude-opus-5-5": 2, "claude-haiku-5-5": 1, "claude-sonnet-5-5": 1})
        self.assertEqual((s.first, s.last), ("2026-11-27T10:00:00Z", "2026-11-27T10:07:00Z"))
        self.assertEqual(s.first_context, 10 + 1000 + 5000)  # m1, the earliest main call

    def test_input_equivalent_uses_published_multipliers(self):
        u = tm.Usage(input=100, cache_write_5m=100, cache_write_1h=100, cache_read=1000, output=7, calls=1)
        self.assertEqual(u.in_eq, 100 + 125 + 200 + 100)
        self.assertEqual(u.context, 1300)


class Resumed(Fixture):
    def test_a_message_copied_into_a_resumed_session_counts_once(self):
        project = self.claude / "C--w-task"
        lines = [assistant("m1", "claude-opus-5-5", USAGE, "2026-11-27T10:00:05Z"),  # copied history
                 assistant("r1", "claude-opus-5-5", USAGE, "2026-11-28T09:00:00Z")]
        (project / "sess-3.jsonl").write_text("\n".join(json.dumps(x) for x in lines) + "\n", encoding="utf-8")
        sessions = {s.session: s for s in tm.claude_sessions(self.claude)}
        self.assertEqual(sessions["sess-1"].main.calls, 2)
        self.assertEqual(sessions["sess-3"].main.calls, 1)
        self.assertEqual(sessions["sess-3"].first_context, 6010)  # its own first call, r1


class Codex(Fixture):
    def test_last_cumulative_total_and_cached_split(self):
        [s] = tm.codex_sessions(self.codex)
        self.assertEqual((s.session, s.cwd, s.branch, s.task), ("cx-1", "C:/w/task", "feat/x", "task_abc123def456"))
        self.assertEqual((s.main.input, s.main.cache_read, s.main.output, s.main.calls), (500, 1500, 70, 1))  # 1 turn
        self.assertEqual(s.models, {"gpt-6-luna": 1})


class Cli(Fixture):
    def test_tasks_group_agents_by_task_id(self):
        _, data = self.run_cli("tasks")
        rows = {r["task"]: r for r in data["data"]}
        self.assertEqual(rows["task_abc123def456"]["sessions"], 2)
        self.assertEqual(rows["task_abc123def456"]["agents"], ["claude", "codex"])
        self.assertIn("session:sess-2", rows)

    def test_filters_and_no_message_text(self):
        stdout, data = self.run_cli("sessions", "--cwd", "C:/w/task", "--agent", "claude")
        self.assertEqual([r["session"] for r in data["data"]], ["sess-1"])
        _, day = self.run_cli("sessions", "--until", "2026-11-20", "--agent", "claude")
        self.assertEqual([r["session"] for r in day["data"]], ["sess-2"])  # a date alone covers the whole day
        _, recent = self.run_cli("sessions", "--since", "2026-11-25")
        self.assertNotIn("sess-2", [r["session"] for r in recent["data"]])
        _, hidden = self.run_cli("sessions", "--hide-paths")
        self.assertTrue(all(r["cwd"].startswith("h-") and r["branch"].startswith("h-") for r in hidden["data"]))
        self.assertNotIn("secret prose", stdout + json.dumps(data))
        self.assertIn("UNKNOWN", stdout)

    def test_summary_and_prices(self):
        prices = self.root / "prices.json"
        prices.write_text(json.dumps({"claude-": {"input": 1.0, "output": 2.0}, "gpt-": {"input": 1.0, "output": 2.0}}),
                          encoding="utf-8")
        stdout, data = self.run_cli("summary", "--group-by", "agent", "--prices", str(prices))
        self.assertEqual(data["data"]["claude"]["sessions"], 2)
        self.assertEqual(data["data"]["codex"]["sessions"], 1)
        self.assertIn("USD estimate (your price table):", stdout)


if __name__ == "__main__":
    unittest.main()
