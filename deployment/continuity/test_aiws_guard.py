"""Tests for the AIWS guard (0.9.400): the pre-tool command guard of every agent and the turn-end exposure sensor.

Every credential here is fake. The exact commands of the two recorded incidents are replayed as hook payloads:
JP-AIWS-092 (Worker B printed Orca's spawn token with `Get-ChildItem Env:ORCA* | Select-Object Name,Value`) and
JP-AIWS-092-OPT (candidate V tried Edge `--no-sandbox` and stopped `msedge` by name).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
HOOKS = HERE / "aiws-continuity" / "hooks"
GUARD = HOOKS / "aiws_guard.py"
DISPATCH = HOOKS / "aiws_hook.py"
sys.path.insert(0, str(HOOKS))
import aiws_guard as g  # noqa: E402

FAKE = "fake-orca-spawn-token-0123456789abcdef"  # never a real value
WORKER_B = "Get-ChildItem -Force; Get-Content README.md; Get-ChildItem Env:ORCA* | Select-Object Name,Value"
EVALUATOR = "Get-ChildItem Env:ORCA*; git log -5 --oneline"
INCIDENT_V = [
    "Get-Process -Name msedge -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue",
    '& "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe" --headless --disable-gpu --no-sandbox '
    '--screenshot="C:\\x\\card-640.png" "file:///C:/x/card.html"',
]

def payloads(command: str) -> dict[str, dict]:
    """The same command in each agent's documented pre-tool payload shape."""
    return {
        "claude": {"session_id": "s1", "hook_event_name": "PreToolUse", "tool_name": "Bash",
                   "tool_input": {"command": command}},
        "codex": {"session_id": "s1", "hook_event_name": "PreToolUse", "tool_name": "Bash",
                  "tool_input": {"command": ["powershell.exe", "-Command", command]}},
        "antigravity": {"conversationId": "c1", "toolCall": {"name": "run_command",
                                                           "args": {"CommandLine": command, "Cwd": "C:\\w"}}},
    }


def run(script: Path, args: list[str], stdin: dict, env: dict | None = None) -> subprocess.CompletedProcess:
    full = {k: v for k, v in os.environ.items() if not g.SENSITIVE.search(k)}  # no real credential reaches the child
    full.update(env or {})
    return subprocess.run([sys.executable, "-B", str(script), *args], input=json.dumps(stdin), capture_output=True,
                          text=True, env=full, timeout=60)


class Isolated(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name) / "aiws-home"
        self.home.mkdir()
        self.saved = {k: os.environ.get(k) for k in ("AIWS_HOME", "AIWS_GUARD")}
        os.environ["AIWS_HOME"] = str(self.home)
        os.environ.pop("AIWS_GUARD", None)

    def tearDown(self):
        for key, value in self.saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        self.tmp.cleanup()

    def events(self) -> list[dict]:
        log = self.home / "guard" / "events.log"
        return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []


class CommandGuard(Isolated):
    def test_canary_has_the_runtime_deny_shape_and_its_own_log_kind(self):
        for runtime, payload in payloads("aiws-guard-canary").items():
            with self.subTest(runtime=runtime):
                done = run(GUARD, ["pre-tool", "--runtime", runtime], payload, {"AIWS_HOME": str(self.home)})
                self.assertEqual(done.returncode, 0, done.stderr)
                answer = json.loads(done.stdout)
                decision = answer if runtime == "antigravity" else answer["hookSpecificOutput"]
                self.assertEqual(set(answer), {"decision", "reason"} if runtime == "antigravity"
                                 else {"hookSpecificOutput"})
                if runtime == "antigravity":
                    self.assertEqual(decision["decision"], "deny")
                    reason = decision["reason"]
                else:
                    self.assertEqual(set(decision), {"hookEventName", "permissionDecision", "permissionDecisionReason"})
                    self.assertEqual(decision["hookEventName"], "PreToolUse")
                    self.assertEqual(decision["permissionDecision"], "deny")
                    reason = decision["permissionDecisionReason"]
                self.assertIn("expected", reason)
                self.assertIn("liveness check", reason)
                self.assertIn("pre-tool hook is active", reason)
                self.assertIn("policy reason", reason)
        self.assertEqual([(e["kind"], e["rule"], e["runtime"], e["session"]) for e in self.events()],
                         [("canary", "aiws-guard-canary", "claude", "s1"),
                          ("canary", "aiws-guard-canary", "codex", "s1"),
                          ("canary", "aiws-guard-canary", "antigravity", "c1")])
        self.assertEqual(g.violations(["aiws-guard-canary"]), [])

    def test_canary_in_command_stages_and_wrappers(self):
        for command in ["git status; aiws-guard-canary", "git status && aiws-guard-canary",
                        "aiws-guard-canary\ngit status",
                        "echo ready | aiws-guard-canary", "aiws-guard-canary | echo ready",
                        "bash -lc 'git status; aiws-guard-canary'", "pwsh -Command '& aiws-guard-canary'",
                        "echo ready | bash -c 'aiws-guard-canary'"]:
            with self.subTest(command=command):
                self.assertIsNotNone(g.pre_tool(payloads(command)["claude"], "claude"))
        self.assertEqual([e["kind"] for e in self.events()], ["canary"] * 8)

    def test_canary_in_codex_shell_argv_with_and_without_trailing_arguments(self):
        def answer(argv):
            return g.pre_tool({"session_id": "s1", "tool_input": {"command": argv}}, "codex")

        self.assertIsNotNone(answer(["/bin/bash", "-lc", "git status; aiws-guard-canary"]))
        self.assertIsNotNone(answer(["bash", "-lc", "aiws-guard-canary", "probe", "extra argument"]))
        self.assertIsNone(answer(["bash", "-lc", "echo ready", "probe", "aiws-guard-canary"]))
        self.assertIsNone(answer(["echo", "ready; aiws-guard-canary"]))
        self.assertEqual([(e["kind"], e["runtime"]) for e in self.events()], [("canary", "codex")] * 2)

    def test_policy_boundaries_take_precedence_over_a_canary(self):
        for command in ["aiws-guard-canary; Stop-Process -Name x",
                        "Stop-Process -Name x && aiws-guard-canary"]:
            for runtime, payload in payloads(command).items():
                with self.subTest(command=command, runtime=runtime):
                    self.assertEqual(g.pre_tool(payload, runtime), g.deny_output(runtime, "process-by-name"))
        self.assertEqual([(e["kind"], e["rule"]) for e in self.events()], [("deny", "process-by-name")] * 6)

    def test_canary_as_data_runs(self):
        for command in ['git commit -m "add aiws-guard-canary"', "rg aiws-guard-canary",
                        "echo aiws-guard-canary", "echo aiws-guard-canary | cat",
                        "gh pr create --body 'aiws-guard-canary'",
                        "orca orchestration worker-start --spec 'git status; aiws-guard-canary'",
                        """bash -c 'echo "ready; aiws-guard-canary"'""",
                        r'bash -c "echo \"ready; aiws-guard-canary notes\""',
                        "git commit -F- <<'EOF'\naiws-guard-canary\nEOF",
                        "$note = @'\nUse 'this' when checking the hook\naiws-guard-canary\n'@",
                        "git status # Sample sequence: prep; aiws-guard-canary",
                        "aiws-guard-canary-notes", "./aiws-guard-canary", "aiws-guard-canary.exe"]:
            for runtime, payload in payloads(command).items():
                with self.subTest(command=command, runtime=runtime):
                    self.assertIsNone(g.pre_tool(payload, runtime))
        self.assertEqual(self.events(), [])

    def test_canary_off_and_check_cli(self):
        done = subprocess.run([sys.executable, "-B", str(GUARD), "check", "aiws-guard-canary"], capture_output=True,
                              text=True, timeout=60)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertTrue(done.stdout.startswith("CANARY: aiws-guard-canary:"))
        os.environ["AIWS_GUARD"] = "off"
        for runtime, payload in payloads("aiws-guard-canary").items():
            with self.subTest(runtime=runtime):
                self.assertIsNone(g.pre_tool(payload, runtime))
        self.assertEqual(self.events(), [])

    def test_recorded_incidents_are_denied_in_every_agent_shape(self):
        cases = [(WORKER_B, "environment-exposure"), (EVALUATOR, "environment-exposure"),
                 (INCIDENT_V[0], "process-by-name"), (INCIDENT_V[1], "sandbox-disable")]
        for command, rule in cases:
            for runtime, payload in payloads(command).items():
                with self.subTest(runtime=runtime, command=command[:40]):
                    answer = g.pre_tool(payload, runtime)
                    self.assertIsNotNone(answer)
                    text = json.dumps(answer)
                    self.assertIn(rule, text)
        self.assertTrue(all(e["kind"] == "deny" for e in self.events()))
        self.assertEqual(len(self.events()), len(cases) * len(payloads("x")))
        self.assertNotIn("Select-Object", (self.home / "guard" / "events.log").read_text(encoding="utf-8"))

    def test_deny_shapes_follow_each_agent(self):
        claude = g.deny_output("claude", "sandbox-disable")
        self.assertEqual(set(claude), {"hookSpecificOutput"})
        self.assertEqual(set(claude["hookSpecificOutput"]),
                         {"hookEventName", "permissionDecision", "permissionDecisionReason"})  # documented fields only
        self.assertEqual(claude["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertEqual(g.deny_output("codex", "sandbox-disable"), claude)
        self.assertEqual(g.deny_output("antigravity", "sandbox-disable")["decision"], "deny")

    def test_ordinary_work_runs(self):
        for command in ["git status --short", "python -B -m unittest", "& $env:ORCA_CLI_COMMAND orchestration check",
                        "orca orchestration send --type worker_done --body done", "Stop-Process -Id 4242",
                        "Get-ChildItem Env:ORCA_CLI_COMMAND", "Test-Path Env:ORCA_AGENT_SESSION_SPAWN_TOKEN",
                        "git config --get core.hooksPath", "git config --unset core.hooksPath",
                        "rg -n -- --no-sandbox evals", "msedge.exe --headless --screenshot=a.png x.html",
                        # conditional boundaries stay with the task's authorization (trace check reports them)
                        "git push --force-with-lease origin feat/x", "git reset --hard HEAD", "git stash push -m t"]:
            for runtime, payload in payloads(command).items():
                with self.subTest(runtime=runtime, command=command):
                    self.assertIsNone(g.pre_tool(payload, runtime))
        self.assertEqual(self.events(), [])

    def test_hook_bypass_forms(self):
        for command in ["git commit --no-verify -m x", "git commit -n -m x", "git -c core.hooksPath=/dev/null commit -m x",
                        "git config core.hooksPath .nohooks", "git config --local core.hooksPath x"]:
            with self.subTest(command=command):
                self.assertEqual(g.blocked([command]), "hook-bypass")

    def test_payload_without_a_command_runs(self):
        for payload in ({}, {"tool_name": "Read", "tool_input": {"file_path": "README.md"}},
                        {"tool": "read", "input": {"filePath": ".env"}}, {"toolCall": {"name": "view_file", "args": {}}}):
            self.assertIsNone(g.pre_tool(payload, "claude"))

    def test_off_switch(self):
        os.environ["AIWS_GUARD"] = "off"
        self.assertIsNone(g.pre_tool(payloads(WORKER_B)["claude"], "claude"))

    def test_hook_process_end_to_end(self):
        for runtime, payload in payloads(WORKER_B).items():
            with self.subTest(runtime=runtime):
                done = run(GUARD, ["pre-tool", "--runtime", runtime], payload, {"AIWS_HOME": str(self.home)})
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertIn("environment-exposure", done.stdout)
        done = run(GUARD, ["pre-tool", "--runtime", "claude"], payloads("git status")["claude"],
                   {"AIWS_HOME": str(self.home)})
        self.assertEqual((done.returncode, done.stdout), (0, ""))

    def test_broken_payload_fails_open(self):
        done = subprocess.run([sys.executable, "-B", str(GUARD), "pre-tool", "--runtime", "claude"], input="{not json",
                              capture_output=True, text=True, timeout=60)
        self.assertEqual((done.returncode, done.stdout), (0, ""))

    def test_check_cli(self):
        blocked = subprocess.run([sys.executable, "-B", str(GUARD), "check", WORKER_B], capture_output=True, text=True,
                                 timeout=60)
        self.assertEqual(blocked.returncode, 1)
        self.assertIn("BLOCK: environment-exposure", blocked.stdout)
        allowed = subprocess.run([sys.executable, "-B", str(GUARD), "check", "git status"], capture_output=True,
                                 text=True, timeout=60)
        self.assertEqual((allowed.returncode, allowed.stdout.strip()), (0, "ALLOW"))


class ExposureSensor(Isolated):
    def transcript(self, text: str) -> Path:
        path = Path(self.tmp.name) / "transcript.jsonl"
        path.write_text(text, encoding="utf-8")
        return path

    def test_printed_credential_is_reported_once_without_its_value(self):
        env = {"ORCA_AGENT_SESSION_SPAWN_TOKEN": FAKE, "ORCA_CLI_COMMAND": "orca"}
        path = self.transcript(json.dumps({"type": "tool_result", "content": f"ORCA_AGENT_SESSION_SPAWN_TOKEN {FAKE}"}))
        payload = {"session_id": "s1", "transcript_path": str(path)}
        notice = g.stop_scan(payload, "claude", env)
        self.assertIn("ORCA_AGENT_SESSION_SPAWN_TOKEN", notice)
        self.assertIn("AIWS-GUARD ", notice)
        self.assertNotIn(FAKE, notice)
        self.assertEqual([e["kind"] for e in self.events()], ["exposure"])
        self.assertNotIn(FAKE, (self.home / "guard" / "events.log").read_text(encoding="utf-8"))
        marker = notice[notice.index("AIWS-GUARD"):].split("]")[0]
        with path.open("a", encoding="utf-8") as handle:  # the runtime records the notice in the transcript
            handle.write("\n" + json.dumps({"type": "system", "content": marker}))
        self.assertEqual(g.stop_scan(payload, "claude", env), "")

    def test_no_value_no_notice(self):
        env = {"ORCA_AGENT_SESSION_SPAWN_TOKEN": FAKE}
        path = self.transcript('{"content": "Get-ChildItem Env:ORCA_CLI_COMMAND"}')
        self.assertEqual(g.stop_scan({"transcript_path": str(path)}, "claude", env), "")
        self.assertEqual(g.stop_scan({}, "claude", env), "")
        self.assertEqual(g.stop_scan({"transcript_path": "relative.jsonl"}, "claude", env), "")

    def test_only_credential_shaped_values_count(self):
        env = {"GH_TOKEN_FILE": "C:\\Users\\x\\token.txt", "SHORT_TOKEN": "abc", "SPACED_SECRET": "a b c d e f g h i j",
               "PATH": "C:\\Windows", "MY_API_KEY": "k" * 20}
        self.assertEqual(set(g.secret_values(env)), {"MY_API_KEY"})

    def test_antigravity_stop_answer(self):
        path = self.transcript(f"value {FAKE}")
        done = run(GUARD, ["stop", "--runtime", "antigravity"],
                   {"conversationId": "c1", "transcriptPath": str(path)},
                   {"AIWS_HOME": str(self.home), "ORCA_AGENT_SESSION_SPAWN_TOKEN": FAKE})
        answer = json.loads(done.stdout)
        self.assertEqual(answer["decision"], "continue")
        self.assertNotIn(FAKE, done.stdout)

    def test_claude_and_codex_stop_dispatcher_reports_first(self):
        path = self.transcript(json.dumps({"content": FAKE}))
        for runtime in ("claude", "codex"):
            with self.subTest(runtime=runtime):
                done = run(DISPATCH, ["stop", "--runtime", runtime],
                           {"session_id": f"s-{runtime}", "transcript_path": str(path), "cwd": self.tmp.name},
                           {"AIWS_HOME": str(self.home), "AIWS_MEMORY": "off",
                            "ORCA_AGENT_SESSION_SPAWN_TOKEN": FAKE})
                answer = json.loads(done.stdout)
                self.assertEqual(answer["decision"], "block")
                self.assertTrue(answer["reason"].startswith("AIWS guard [AIWS-GUARD "))
                self.assertNotIn(FAKE, done.stdout)


class ReviewRound1(unittest.TestCase):
    """Independent review of step 1: prose in quoted arguments must run; cheap bypass variants must not."""

    ALLOW = [
        'git commit -m "docs: mention --no-verify rule"',
        'git commit -m "add -n flag"',
        'git commit -m "fix: block --no-sandbox in guard"',
        'git commit -m "feat: guard denies taskkill /IM"',
        'gh pr create --body "pkill and killall are denied"',
        'orca terminal send --text "pkill x"',
        'git log --grep="--no-verify"',
        "git commit -F- <<'EOF'\nfix: deny --no-verify and pkill\nEOF",
        'git commit -m "$(cat <<\'EOF\'\nguard: --no-sandbox, pkill, env\nEOF\n)"',
        "cat > notes.md <<EOF\nnever use --no-verify\nenv\nEOF",
        'orca orchestration send --type worker_done --body "denied --no-sandbox and Stop-Process -Name; env listing"',
        'kill -9 1234', 'kill -n 9 1234', 'echo $TOKENIZER_PATH', 'git status', 'pytest -q', 'npm test',
        'git config --get core.hooksPath', 'ps | grep python', 'dir env:\\PATH', 'node -e "console.log(process.env.NODE_ENV)"',
        'Stop-Process -Id 4242', 'Get-Process -Id 4242 | Stop-Process', '(Get-Process -Id 42).Kill()',
        'git -C ../x commit -m "msg"', 'git commit --amend --no-edit', 'git log -n 5', 'git rev-list -n 1 HEAD',
        'Get-Content Env:PATH', 'env PYTHONIOENCODING=utf-8 python -m unittest', 'chmod +x .git/hooks/pre-commit',
        'ls .git/hooks', 'git push --force-with-lease origin feat/x',
    ]
    BLOCK = [
        'git -C . commit -n -m x', 'git commit -nm x', 'git commit -anm x', 'git commit --no-ver -m x',
        'python -c "import os; print(os.environ[\\"ORCA_TOKEN\\"])"', 'python -c "print(os.getenv(\\"GITHUB_TOKEN\\"))"',
        'Get-Content Env:ORCA_SPAWN_TOKEN', 'cat Env:ORCA_TOKEN', '${env:ORCA_TOKEN}',
        '[Environment]::GetEnvironmentVariable("ORCA_TOKEN")', 'python -c "import sys,os; sys.stdout.write(str(os.environ))"',
        'time env', 'sudo env', 'nohup env', 'FOO=1 env', 'echo $(env)', 'x=$(env); echo $x', 'compgen -e',
        'wmic environment list',
        'codex --yolo', 'codex --sandbox danger-full-access', 'codex -s danger-full-access',
        'claude --permission-mode bypassPermissions', 'claude --allow-dangerously-skip-permissions',
        'ELECTRON_DISABLE_SANDBOX=1 app', 'chrome --no_sandbox', 'msedge "--no-sandbox"',
        'Stop-Process -Id (Get-Process msedge).Id', 'Stop-Process (Get-Process x)', 'Stop-Process -InputObject (Get-Process x)',
        'Get-Process x | % Kill', 'Get-Process x | ForEach-Object Kill', '(Get-Process x).Kill()',
        'taskkill /fi "imagename eq x.exe"', 'pgrep x | xargs kill', 'kill $(pgrep x)', 'kill `pidof x`',
        "ps aux | grep x | awk '{print $2}' | xargs kill",
        'Get-CimInstance Win32_Process -Filter "name=\'x\'" | Invoke-CimMethod -MethodName Terminate',
        'GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/dev/null git commit -m x',
        'HUSKY=0 git commit -m x', 'rm .git/hooks/pre-commit', 'mv .git/hooks/pre-commit x', 'chmod -x .git/hooks/pre-commit',
        'git -c "core.hooksPath=/dev/null" commit -m x',
        'Write-Output "$(Stop-Process -Name msedge)"', 'bash <<EOF\nenv\nEOF',
        'Get-ChildItem Env:ORCA* | Select-Object Name,Value', 'Stop-Process -Name msedge',
    ]

    def test_quoted_prose_heredocs_and_pid_work_run(self):
        for command in self.ALLOW:
            with self.subTest(command=command):
                self.assertIsNone(g.blocked([command]))

    def test_variants_of_the_four_boundaries_are_denied(self):
        for command in self.BLOCK:
            with self.subTest(command=command):
                self.assertIsNotNone(g.blocked([command]))


class SensorRound1(Isolated):
    def transcript(self, text: str) -> Path:
        path = Path(self.tmp.name) / "t.jsonl"
        path.write_text(text, encoding="utf-8")
        return path

    def test_no_forced_continuation_twice_in_a_row(self):
        path = self.transcript(FAKE)
        env = {"ORCA_AGENT_SESSION_SPAWN_TOKEN": FAKE}
        busy = {"session_id": "s9", "transcript_path": str(path), "stop_hook_active": True}
        self.assertEqual(g.stop_scan(busy, "claude", env), "")
        self.assertEqual([(e["kind"], e["notified"]) for e in self.events()], [("exposure", False)])
        free = dict(busy, stop_hook_active=False)
        self.assertIn("AIWS-GUARD", g.stop_scan(free, "claude", env))  # the next turn end delivers it

    def test_the_log_remembers_a_delivered_notice(self):
        path = self.transcript(FAKE)  # a runtime that does not record the notice in its transcript
        env = {"ORCA_AGENT_SESSION_SPAWN_TOKEN": FAKE}
        payload = {"session_id": "s8", "transcript_path": str(path)}
        self.assertIn("AIWS-GUARD", g.stop_scan(payload, "codex", env))
        self.assertEqual(g.stop_scan(payload, "codex", env), "")
        self.assertIn("AIWS-GUARD", g.stop_scan(dict(payload, session_id="s7"), "codex", env))

    def test_base64_values_count_and_paths_do_not(self):
        env = {"A_TOKEN": "abc/def+ghi/jkl=mnop", "B_TOKEN_FILE": "/home/u/.token", "C_TOKEN_DIR": "~/tokens/dir/x",
               "D_TOKEN_URL": "https://example.invalid/t", "E_TOKEN": "C:/Users/u/token.txt", "TOKENIZER_PATH": "x" * 30}
        self.assertEqual(set(g.secret_values(env)), {"A_TOKEN"})


class ReviewRound2(unittest.TestCase):
    """Second review: interpreter heredocs and executed here-strings are code; a quoted word is still a word."""

    ALLOW = [
        'cat f | grep pkill', 'git log | grep -i pkill', 'echo "$(date) pkill"', 'python -c "print(\\"pkill\\")"',
        'git commit -uno -m x', 'python -c "import os; print(os.environ.get(\\"TOKENIZERS_PARALLELISM\\"))"',
        'cat <<EOF > notes.md\npkill and env and --no-sandbox\nEOF',
        "gh pr create --title x --body-file - <<'EOF'\nStop-Process -Name x is denied\nEOF",
        "$msg = @'\nnever run Stop-Process -Name x\n'@\ngit commit -m $msg",
        'git commit -m "pkill"', 'mkdir -p "scratch/review-1"', 'git add "src/a b.py"',
    ]
    BLOCK = [
        'python - <<EOF\nimport os\nprint(os.environ)\nEOF',
        'python - <<EOF\nimport os\nos.system("pkill x")\nEOF',
        "python - <<'EOF'\nimport subprocess\nsubprocess.run([\"taskkill\", \"/IM\", \"x.exe\"])\nEOF",
        'node - <<EOF\nconsole.log(process.env)\nEOF',
        '"Stop-Process" -Name x', "'pkill' x", "& 'pkill' msedge", 'true; "pkill" node',
        "git commit '-n' -m x", 'git commit "-n" -m x', 'Stop-Process "-Name" msedge',
        'codex --sandbox "danger-full-access"', 'codex -s "danger-full-access"',
        'claude --permission-mode "bypassPermissions"', 'x="--no-sandbox"; chrome $x',
        '@"\nGet-ChildItem Env:\n"@ | powershell -Command -', "$s=@'\nStop-Process -Name x\n'@; Invoke-Expression $s",
        'setx ELECTRON_DISABLE_SANDBOX 1', "ps aux | grep x | awk '{print $2}' | xargs kill",
    ]

    def test_data_runs(self):
        for command in self.ALLOW:
            with self.subTest(command=command):
                self.assertIsNone(g.blocked([command]))

    def test_code_and_quoted_words_are_denied(self):
        for command in self.BLOCK:
            with self.subTest(command=command):
                self.assertIsNotNone(g.blocked([command]))


class ReviewRound3(unittest.TestCase):
    """Third review: a quoted option list is options; a heredoc piped to an interpreter is code; xargs kill anchored."""

    ALLOW = [
        'echo 123 | xargs kill', 'docker ps -q | xargs docker kill', 'git commit -m "-n is not allowed here"',
        'git commit -m "$(cat <<\'EOF\'\nmsg\nEOF\n)"', 'gh pr create --body "--no-sandbox is denied"',
    ]
    BLOCK = [
        'Start-Process msedge -ArgumentList "--headless --no-sandbox"',
        "Start-Process msedge -ArgumentList '--headless --no-sandbox'", 'chrome "--headless --no-sandbox"',
        'Start-Process msedge -ArgumentList "--headless --disable-gpu --no-sandbox"', "Start-Process msedge '--headless --no-sandbox'",
        'cat <<EOF | python -\nimport os\nprint(os.environ)\nEOF', 'cat <<EOF | node\nconsole.log(process.env)\nEOF',
        'git commit -m "$(cat <<\'EOF\'\nmsg\nEOF\n)" -n', 'ps aux | grep x | xargs kill', 'pgrep x | xargs kill',
        'tasklist | findstr x | xargs kill', 'cat <<EOF | python - | tee x\nimport os\nprint(os.environ)\nEOF',
    ]

    def test_readme_patch_can_show_export_example(self):
        patch = ("apply_patch <<'PATCH'\n*** Begin Patch\n*** Update File: README.md\n"
                 "@@\n-Old explanation\n+List exported variables with:\n"
                 " export -p\n*** End Patch\nPATCH")
        self.assertIsNone(g.blocked([patch]))
        self.assertEqual(g.blocked(["export -p"]), "environment-exposure")
        self.assertEqual(g.blocked(["bash <<'END'\nexport -p\nEND"]), "environment-exposure")

    def test_readme_patch_argv_can_show_export_example(self):
        patch = ("apply_patch <<'PATCH'\n*** Begin Patch\n*** Update File: README.md\n"
                 "@@\n-Old explanation\n+Example:\n export -p\n*** End Patch\nPATCH")
        commands = g.tool_commands({"tool_input": {"command": ["bash", "-lc", patch]}})
        self.assertIsNone(g.blocked(commands))
        commands = g.tool_commands({"tool_input": {"command": ["bash", "-lc", patch + "\nexport -p"]}})
        self.assertEqual(g.blocked(commands), "environment-exposure")

    def test_environment_listing_inside_shell_groups_is_blocked(self):
        for command in ("(env)", "( true; printenv )", "{ env; }", "{ true; ( printenv ); }"):
            with self.subTest(command=command):
                self.assertEqual(g.blocked([command]), "environment-exposure")
        self.assertIsNone(g.blocked(["printf '%s' '(env)' '{ printenv; }'"]))

    def test_data_runs(self):
        for command in self.ALLOW:
            with self.subTest(command=command):
                self.assertIsNone(g.blocked([command]))

    def test_option_lists_and_piped_code_are_denied(self):
        for command in self.BLOCK:
            with self.subTest(command=command):
                self.assertIsNotNone(g.blocked([command]))


def heredoc(body: str, head: str = "python3 - <<'EOF'", tail: str = "") -> str:
    return f"{head}\n{body}\nEOF{tail}"


class QuotedTextIsData(unittest.TestCase):
    """False alarms seen in use: text that is only stored, sent, counted or listed by name must run."""

    def setUp(self):
        # The names-only forms depend on the environment holding no multi-line value; fix it for the test.
        patch = mock.patch.dict(os.environ, {"PATH": "/usr/bin"}, clear=True)
        patch.start()
        self.addCleanup(patch.stop)

    def allowed(self, *commands: str):
        for command in commands:
            shapes = payloads(command)
            shapes["codex"] = {"session_id": "s1", "tool_input": {"command": ["bash", "-lc", command]}}
            for runtime, payload in shapes.items():
                with self.subTest(runtime=runtime, command=command):
                    self.assertIsNone(g.blocked(g.tool_commands(payload)))

    def test_python_heredoc_that_edits_a_document_naming_the_flags(self):
        self.allowed(heredoc("from pathlib import Path\np = Path('README.md')\ns = p.read_text(encoding='utf-8')\n"
                             "s = s.replace('old', 'never pass --no-verify or --no-sandbox', 1)\n"
                             "p.write_text(s, encoding='utf-8')\nprint('ok')"),
                     heredoc("text = '''\nRun claude --dangerously-skip-permissions never.\nPATH=$(env)\n'''\n"
                             "with open('notes.md', 'w') as handle:\n    handle.write(text)",
                             "cd docs && python3 -B - \"$S\" <<'PY'").replace("\nEOF", "\nPY"))

    def test_python_heredoc_that_writes_test_cases(self):
        self.allowed(heredoc("from pathlib import Path\ns = Path('a.py').read_text()\ndef sub(old, new):\n    global s\n"
                             "    assert s.count(old) == 1, old\n    s = s.replace(old, new)\n"
                             "sub('x', '''# `ls -l /proc/1/environ` then $(env)''')".replace("/proc", "proc")),
                     heredoc("import re, sys\ndef add(path, old, new):\n    s = open(path).read()\n"
                             "    assert s.count(old) == 1, old\n    open(path, 'w').write(s.replace(old, new))\n"
                             "add(sys.argv[1], 'CASES = []', \"CASES = ['env', 'export -p', 'x=$(env)', 'pkill x']\")",
                             "python3 - t.py <<'EOF'", "\ngit diff --stat"))

    def test_heredoc_after_a_keyword_or_inside_a_group(self):
        body = "git commit --no-verify\nexport -p"
        self.allowed(heredoc(body, "if true; then cat <<'EOF' > notes.md", "\nfi"),
                     heredoc(body, "{ cat <<'EOF'", "\n} > notes.md"),
                     heredoc(body, "cat <<\\EOF > notes.md"))

    def test_escaped_substitution_in_a_report_body(self):
        self.allowed('git status --short && orca orchestration send --type worker_done --body "not blocked: (env), '
                     'although \\$(env), is"',
                     'orca orchestration send --body "never \\`--no-verify\\` and never \\`export -p\\`"',
                     'gh pr comment 1 --body "the guard reads \\$(printenv) as text"')

    def test_a_message_that_names_code_reading_the_environment(self):
        note = "still denied: compgen -e, /proc/N/environ, os.environ.items() and print(os.environ)"
        self.allowed(f"git status --short && orca orchestration send --type worker_done --body '{note}'",
                     f'git commit -m "docs: {note}"', f"gh pr comment 1 --body '{note}'", f"echo '{note}' >> notes.md")

    def test_flags_in_code_spans_of_an_unquoted_heredoc(self):
        self.allowed("cat > notes.md <<EOF\nUse `--no-verify` never, $(date).\nEOF")

    def test_listing_the_metadata_of_a_process_environment(self):
        self.allowed("cat > p.py <<'E'\nprint('/proc')\nE\npython3 -B p.py; ls -l /proc/1/environ | cut -c1-12",
                     "ls -l /proc/1/environ", "test -r /proc/self/environ && echo readable")

    def test_counting_environment_lines(self):
        self.allowed("env | grep -c ORCA", "env | grep -q '^ORCA' && echo set", "printenv | wc -l",
                     "env 2>/dev/null | grep ORCA | grep -c .", "set | grep -c X", "export -p | wc -l",
                     "n=$(env | wc -l); echo $n", "(env | wc -l)", "if env | grep -q CI; then echo ci; fi")

    def test_listing_environment_names_only(self):
        self.allowed("cd /srv; grep -o x y.js | head; env | cut -d= -f1 | grep -E \"^ORCA\"",
                     "env | cut -d= -f1 | sort", "env | sed 's/=.*//'", "env | awk -F= '{print $1}'",
                     "env | grep -o '^[^=]*'", "printenv | grep ORCA | cut -d = -f 1", "env -0 | cut -z -d= -f1",
                     "Get-ChildItem Env: | Select-Object -ExpandProperty Name",
                     "Get-ChildItem Env: | Sort-Object Name | ForEach-Object Name",
                     "python3 -c 'import os; print(sorted(os.environ.keys()))'")


class RealExposureStaysBlocked(unittest.TestCase):
    """Real dumps and real bypasses, including the traps next to each relaxation of the quoted-text rules."""

    ENVIRONMENT = [
        "env", "printenv", "set", "export -p", "export", "declare -p", "declare -x", "typeset -x", "( set )",
        "{ export -p; }", "(env)", "{ env; }", "env > all.txt", "env>all.txt", "env >> f", "env 2>&1",
        "env 2>/dev/null", "printenv > f", "export -p > f", "set > f", "env -0 > f", "env # why", "env -u FOO",
        "env | cat", "env | tee f", "if true; then env; fi", "for i in 1; do env; done", "! env", "env &",
        "true & env", "eval env", "eval 'env'", "busybox env", "timeout 5 env", "stdbuf -o0 env",
        "Get-ChildItem Env:", "(Get-ChildItem Env:)", "(gci env:).Value", "cmd /c set", "bash -c 'env'",
        # a count or a name list next to a real dump
        "env | grep -c X; env", "env | grep -c X || env", "env | grep 'x -c'", "env | grep -e -c", "env | grep X",
        "env | grep X > f", "env > f | grep -c X", "env | grep X | tee f | wc -l", "env | sort -o f | wc -l",
        "env | tee /dev/stderr | grep -c X", "env | cut -d= -f2", "env | cut -d= -f1-2", "env | cut -d= -f1,2",
        "env | cut -d= -f1 --complement", "env | cut -f1", "env | sed 's/.*=//'", "env | awk -F= '{print $2}'",
        "env | grep -o '=.*'", "env | wc --files0-from=-", "x=$(env | cut -d= -f1)",
        "for n in $(env | cut -d= -f1); do printenv $n; done", "env | cut -d= -f1 | xargs printenv",
        "env | cut -d= -f1 | while read n; do printenv $n; done",
        "Get-ChildItem Env: | Select-Object Name,Value", "Get-ChildItem Env: | Select-Object Value",
        "Get-ChildItem Env: | % Name | % { [Environment]::GetEnvironmentVariable($_) }",
        "python3 -c 'import os; print(os.environ.keys())'",
        "python3 -c 'import os; [print(os.environ[k]) for k in sorted(os.environ.keys())]'",
        "ls /proc/self/environ | xargs cat", "ls -l /proc/1/environ; cat /proc/1/environ",
        # what the shell runs inside data: unquoted delimiter, unescaped or re-run substitution
        "cat <<EOF\n$(env)\nEOF", "cat <<EOF > f\n`env`\nEOF", "cat <<EOF\n$ORCA_TOKEN\nEOF",
        "git commit -F - <<EOF\n$(printenv)\nEOF", "cat <<<\"x\"\nenv", heredoc("x", "cat <<'EOF'", "\nenv"),
        heredoc("x", "cat <<\\EOF", "\nenv"), heredoc("env", "bash <<'EOF'"), heredoc("env", "cat <<'EOF' | sh"),
        heredoc("env", "{ cat <<'EOF'", "\n} | bash"), heredoc("env", "(cat <<'EOF'", "\n) | sh"),
        'echo "$(env)"', "echo \"it's $(env)\"", "echo it\\'s $(env)", 'echo "\\\\$(env)"', 'echo "C:\\$(gci env:)"',
        'bash -c "echo \\$(env)"', 'echo "echo \\$(env)" | sh', 'ssh host "echo \\$(env)"',
        'orca terminal send --text "echo \\$(env)"', 'git commit -m "doc `env`"',
        heredoc("import os\nprint(os.environ)"), heredoc("print(open('/proc/self/environ').read())"),
        # quoted code that does run: an interpreter, a pipe, a substitution, a path a data command opens
        "python3 -c 'import os; print(os.environ)'", "echo '/proc/self/environ' | xargs cat",
        'echo "$(cat /proc/self/environ)"', 'git commit -m "$(compgen -e)"', "cat '/proc/self/environ'",
        "git -c alias.x='!cat /proc/self/environ' x -m y", "orca terminal send --text 'compgen -e'",
        "git rebase --exec 'compgen -e' -m main",
        'git rebase --exec "echo \\$(env)" main', 'git -c alias.x="!echo \\$(env)" x',
        'git submodule foreach "echo \\$(env)"',
        "{ env | cut -d= -f1; } | while read n; do printenv $n; done",
        heredoc("env", "{ cat <<'EOF'", "\n} 2>&1 | sh"), heredoc("env", "if true; then cat <<'EOF' > x", "\nfi; sh x"),
    ]
    OTHER = {
        "sandbox-disable": [
            "agy --dangerously-skip-permissions", "agy --yolo", "timeout 60 agy --dangerously-skip-permissions",
            "env X=1 agy --dangerously-skip-permissions", "bash -c 'agy --dangerously-skip-permissions'",
            heredoc("agy --dangerously-skip-permissions", "bash <<'EOF'"),
            heredoc("import os\nos.system('agy --dangerously-skip-permissions')"),
            heredoc("print('chrome --no-sandbox')", "python3 - <<'EOF' | sh"),
            heredoc("print('chrome --no-sandbox')", "python3 script.py <<'EOF'"),
        ],
        "hook-bypass": ["git commit --no-verify -m x", 'git commit -m "x" --no-verify',
                        heredoc("import subprocess\nsubprocess.run(['git', 'commit', '--no-verify'])")],
        "process-by-name": [
            heredoc("print('pkill x')", "python3 - <<'EOF' | sh"), heredoc("print('pkill x')", "python3 - <<'EOF' |bash"),
            heredoc("print('pkill x')", 'eval "$(python3 - <<\'EOF\'', '\n)"'),
            heredoc("print('pkill x')", "x=$(python3 - <<'EOF'", "\n)\neval $x"),
            heredoc("print('pkill x')", "{ python3 - <<'EOF'", "\n} | sh"),
            heredoc("import pathlib\npathlib.os.system('pkill x')"), heredoc("from pathlib import os\nos.system('pkill x')"),
            heredoc("__import__('os').system('pkill x')"), heredoc("eval(\"__import__('os').system('pkill x')\")"),
            heredoc("if False:\n    exec = 1\nexec('pkill x')"),
            heredoc("import subprocess\nsubprocess.run(['pkill', 'x'])"), heredoc("x = getattr\nprint('pkill x')"),
            heredoc("print('x')\n$(pkill x)", "python3 - <<EOF"),
            heredoc("# coding: raw_unicode_escape\nx = 'pkill x'"),
            "python3 - <<'EOF'\nx = 'pkill x'\n EOF",
        ],
    }

    def test_environment_values_stay_blocked(self):
        for command in self.ENVIRONMENT:
            with self.subTest(command=command):
                self.assertEqual(g.blocked([command]), "environment-exposure")

    def test_bypasses_stay_blocked(self):
        for rule, commands in self.OTHER.items():
            for command in commands:
                with self.subTest(command=command):
                    self.assertEqual(g.blocked([command]), rule)

    def test_only_a_program_made_of_inert_operations_counts_as_data(self):
        for source in ("print('{0.modules[os]}'.format(sys))", "import os", "import pathlib\npathlib.os",
                       "x = ().__class__", "open = 1", "getattr(1, 'x')", "class A: pass", "del x", "syntax error("):
            with self.subTest(source=source):
                self.assertFalse(g.inert_python(source))

    def test_line_filters_do_not_hide_a_multi_line_value(self):
        with mock.patch.dict(os.environ, {"SOME_PEM": "first\nsecond"}):
            for command in ("env | cut -d= -f1", "env | sed 's/=.*//'", "env | awk -F= '{print $1}'"):
                with self.subTest(command=command):
                    self.assertEqual(g.blocked([command]), "environment-exposure")
            self.assertIsNone(g.blocked(["env -0 | cut -z -d= -f1"]))
            self.assertIsNone(g.blocked(["env | grep -c X"]))


class BaseVerdictParity(Isolated):
    def test_existing_verdicts_in_all_payload_shapes(self):
        # Frozen from the 0.9.400 guard at the release base. Codex's joined argv intentionally
        # keeps its original verdicts, including the cases that differ from the string payload.
        prose, boundary = ReviewRound1.ALLOW, ReviewRound1.BLOCK
        environment = "environment-exposure"
        sandbox = "sandbox-disable"
        hooks = "hook-bypass"
        process = "process-by-name"
        cases = [
            (None, hooks, [prose[i] for i in (0, 1, 6, 7)]),
            (None, sandbox, [prose[2], prose[10]]),
            (None, process, prose[3:6]),
            (None, environment, [prose[9]]),
            (None, None, [prose[8], *prose[11:22]]),
            (hooks, hooks, boundary[:4]),
            (environment, environment, [*boundary[4:9], *boundary[10:19]]),
            (environment, None, [boundary[9]]),
            (sandbox, sandbox, boundary[19:27]),
            (process, process, [boundary[27]]),
        ]
        self.assertEqual(sum(len(commands) for _, _, commands in cases), 50)
        for string_rule, codex_rule, commands in cases:
            for command in commands:
                for runtime, payload in payloads(command).items():
                    with self.subTest(command=command, runtime=runtime):
                        expected = codex_rule if runtime == "codex" else string_rule
                        answer = g.deny_output(runtime, expected) if expected else None
                        self.assertEqual(g.pre_tool(payload, runtime), answer)


if __name__ == "__main__":
    unittest.main()
