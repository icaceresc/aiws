# Guard overhead (step 1)

What the AIEWS guard costs each shell command, measured on the work machine (Windows 11, Python 3.13.17, Claude Code
2.1.332), 40 runs each, 2026-11-27, with the benchmark below. Wall time of one hook process from start to exit,
payload on stdin, as the agent's harness launches it.

| Measurement | p50 ms | p95 ms |
|---|---:|---:|
| `python -B -c pass` (bare interpreter start, the floor) | 97.5 | 156.5 |
| guard, allowed command (`git status --short`) | 199.3 | 310.6 |
| guard, denied command (`Get-ChildItem Env:ORCA* \| Select-Object Name,Value`) | 215.3 | 305.8 |
| guard, allowed 200-line heredoc commit message | 199.8 | 271.9 |
| rule check alone, in process (`blocked()`) | 0.13 | |

Reading: about 100 ms per shell command over a bare Python start, almost all of it loading `re` and `json` and
compiling the rules; matching itself is about 0.1 ms, also for long commands. A first run of the same benchmark under
load (another test suite running) gave 186/276 ms for an allowed command and 98/160 ms for bare Python: the spread
between runs is larger than the difference between allowed and denied. Loading `hashlib`, `pathlib`, `stat` and
`time` only when the turn-end sensor or the log needs them did not change the result measurably and was kept (it
costs nothing).

The turn-end sensor runs inside the existing Stop process for Claude Code and Codex (no new process); its cost is one
read of at most 8 MB of the transcript tail and a substring search per sensitive variable.

Tokens: the guard adds none to a session unless it acts. A denial returns one reason of about 300 characters (~75
tokens); an exposure notice about 400 characters (~100 tokens). Step 2's meter measures sessions; step 3 measures the
live loop's overhead with it.

Benchmark: `python -B evals/aiews-09400/s1-guards/bench_guard.py 40` (from the repository root; it writes only the
guard log of its denied samples to `scratch/s1-bench-home/`).
