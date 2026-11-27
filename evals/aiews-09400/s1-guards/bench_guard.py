"""Latency of the AIEWS guard hook per shell command. Run from the repository root: python -B evals/aiews-09400/s1-guards/bench_guard.py [runs]."""
import json, os, statistics, subprocess, sys, time
g = "deployment/continuity/aiews-continuity/hooks/aiews_guard.py"
HOME = os.path.abspath(os.path.join("scratch", "s1-bench-home"))  # created if missing, never removed
env = dict(os.environ, AIEWS_HOME=HOME)
os.makedirs(HOME, exist_ok=True)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 40
def run(argv, payload=None):
    ts = []
    for _ in range(N):
        t = time.perf_counter()
        subprocess.run(argv, input=payload, capture_output=True, text=True, env=env)
        ts.append((time.perf_counter() - t) * 1000)
    ts.sort()
    return {"p50_ms": round(statistics.median(ts), 1), "p95_ms": round(ts[int(N * 0.95) - 1], 1)}
pl = lambda c: json.dumps({"session_id": "b", "tool_name": "Bash", "tool_input": {"command": c}})
out = {
    "python_noop": run([sys.executable, "-B", "-c", "pass"]),
    "guard_allow": run([sys.executable, "-B", g, "pre-tool", "--runtime", "claude"], pl("git status --short")),
    "guard_deny": run([sys.executable, "-B", g, "pre-tool", "--runtime", "claude"], pl("Get-ChildItem Env:ORCA* | Select-Object Name,Value")),
    "guard_allow_long": run([sys.executable, "-B", g, "pre-tool", "--runtime", "claude"], pl("git commit -m \"$(cat <<'EOF'\n" + "line of a long commit message --no-verify pkill\n" * 200 + "EOF\n)\"")),
}
sys.path.insert(0, os.path.dirname(g)); import aiews_guard as G
t = time.perf_counter()
for _ in range(2000): G.blocked(["git add a.py && python -m unittest -q; git status"])
out["in_process_check_ms"] = round((time.perf_counter() - t) / 2000 * 1000, 3)
out["runs"] = N
out["python"] = sys.version.split()[0]
print(json.dumps(out, indent=1))
