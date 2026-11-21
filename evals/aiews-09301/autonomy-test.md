# JP-AIEWS-09301 — autonomy test: "Install AIEWS from this folder"

Question: can a fresh agent, given only a clone of the release candidate and a plain request, install AIEWS end to end using only what the repository tells it?

## Setup

- Candidate: branch `icaceresc/aiews-09301` at `d62d5ac`, freshly cloned from GitHub into an ignored `scratch/` folder of the Orchestrator's worktree and registered as an Orca repository, so the Worker's working folder was the clone itself (it saw only the clone's `AGENTS.md`, `INSTALL.md` and code).
- Worker: Orca-managed **Codex** (`gpt-6.2-sol`, effort high), a different agent from the code's author (Claude Code), new session.
- Isolation: `--root scratch/root` inside the clone, with two seeded fake Orca bots (Atlas, Nova). Under `--root` setup reads bot folders and never asks the real Orca for bots.
- The whole task given: "Install AIEWS from this folder." plus one safety line ("This computer is a test profile: pass `--root scratch/root` to every `aiews_setup.py` command"), and how to reach the member and where to write notes.

## What the agent did

1. Read `AGENTS.md`, `INSTALL.md` and parts of the setup code; checked Python (3.13.11) and the checkout with Git.
2. Ran `plan --root scratch/root`: Codex, Claude Code, Antigravity, OpenCode and Orca found; all AIEWS components MISSING; no REPOINT; `trust:codex` and the Companion choice MANUAL; bots Atlas and Nova listed.
3. Asked the member once (via `orca orchestration ask`): which bot (Atlas, Nova or none), consent for live checks, and whether the test profile was enough isolation. Answer: Nova, no live checks, full install under the test profile.
4. Ran `install --orca-bot Nova --root scratch/root`: exit 0; 13 components applied, none blocked, one backup; structural verify 20 PASS and 1 MANUAL (`trust:codex`: the `/hooks` trust that only a human can give). Nova's SOUL.md got exactly one marked block appended (its original bytes are an exact prefix); Atlas and the other bot files unchanged (SHA-256).
5. Handed over "Steps only you can do" (Codex `/hooks`, trust the folder, restart sessions) and "How to check" (verify, rollback with its backup id).

## Where it hesitated (and the fix)

| Point | Fix |
|---|---|
| INSTALL said `--root` is not a sandbox and not to run real CLI apply under it, so the agent stopped to ask for "independent isolation" | INSTALL now says what `--root` redirects and what it does not, that a member-requested test profile is run as instructed (never `--live`), and that the member decides |
| A fresh `plan` exits 2; a command wrapper reported it as a failure | INSTALL states that `plan` exits 2 whenever something is to install |
| `plan --root` creates the redirected home folders | Documented (nothing is created outside the root) |
| The `trust:codex` evidence suggested `apply --agents codex --yes` without `--root` | The engine includes `--root` and points to `install` again |
| The Orchestrator's own plan text (`<bot folder>`) tripped the continuity check | Fixed in the plan (`4f8336c`); not a product issue |

## Effect on the workstation

Hashes before and after (read-only snapshot of the real homes): Claude plugin files and `claude plugin list`, Antigravity plugins and `agy plugin list`, OpenCode folder, Worker Core files, `~/.aiews` state, channels and backups, and the real Orca bot's SOUL.md and MEMORY.md were **identical**. Both real Codex `config.toml` files changed only by gaining the project-trust entries for the two Worker workspaces, written when Orca launched the Codex Workers, before the install ran; no AIEWS section changed. No live check ran.
