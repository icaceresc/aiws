# Integrations

AIWS does not need any agent-development environment. Anything that works with only one lives here, one folder each.

## Orca (optional)

[`orca/`](orca/README.md) is for [Orca](https://github.com/stablyai/orca). Without Orca, AIWS installs and works the same.

What the folder holds:

- [`orca/README.md`](orca/README.md): how AIWS is used inside Orca.
- [`orca/companion/`](orca/companion/README.md): the Head of Engineering profile for one Orca bot, its `SOUL.md` block, and the task and reviewer templates.
- [`orca/smart-routing.md`](orca/smart-routing.md): a short guide for quota reading, escalation and cross-family review in Orca. A heuristic, not measured.
- [`orca/orca-requests.md`](orca/orca-requests.md): changes AIWS asks Orca to make.

What the installer does with it: only with `install --orca-bot <name>`, it adds one marked block to that bot's `SOUL.md` after backing the file up. `rollback` removes the block. With `--orca-bot none`, or without the flag, it writes nothing in any bot. Details: [INSTALL.md](../INSTALL.md#the-orca-head-of-engineering-component).

Tested only by its author, on Windows.

## Another environment

Create `integrations/<name>/` with its own `README.md`. Nothing outside the folder should change, except an explicit hook in `deployment/setup`.
