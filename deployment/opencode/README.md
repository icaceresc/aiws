# OpenCode V2 Worker Core — project-local

OpenCode V2 can load the canonical Worker Core through its native project
`instructions` configuration, alongside project `AGENTS.md` and an optional
Environment Adapter. Generate a JSON fragment from this checkout:

```text
python -B deployment/opencode/worker_config.py
```

Review the printed absolute path. In the target project's `opencode.json` or
`opencode.jsonc`, add the path to its existing `instructions` array; preserve all
existing entries and configuration. If no config exists, the printed fragment is a
complete minimal config. Add a separately owned Environment Adapter as another
instruction only when appropriate. Never replace a project's `AGENTS.md` or adapter.

The generator only prints; it neither installs nor changes a target project. The
path points to this checkout's single canonical `worker/aiews-worker.md`, so moving
or deleting the checkout breaks it. On upgrading from 0.8.3, replace an existing `worker/worker_core.md` instruction path with `worker/aiews-worker.md` after reviewing the checkout. To update, update the reviewed checkout and
start a fresh session; to uninstall, remove only the entry previously added. Check
the target file and permissions first. Existing ambient and configured instructions
combine; inspect conflicts and do not assume Worker Core grants harness permissions.

V2 discovers `AGENTS.md`, while V1 also documents a `CLAUDE.md` fallback. This
deployment targets V2, not V1. See [V2 instructions](https://opencode.ai/v2/docs/instructions/)
and [V2 agents](https://opencode.ai/v2/docs/agents/). Native instruction discovery
alone does not establish that a particular launch received the content.

In a disposable project, OpenCode 2.2.5 loaded the canonical file through this
fragment: the A0 session's recorded instruction entry identified its source path
and matched its normalized contents. A0 read a fixture; a separate A1 session
created and read one allowed fixture, which was then removed. Both used
`opencode-go/kimi-k2.7-code` and project-local restrictive permissions. This does
not establish Orca-managed Core loading or validate other models and installations.
A separately managed OpenCode A0 succeeded in Orca; its effective permission mode
was not verified. See the [Orca workflow](../orca/README.md).
