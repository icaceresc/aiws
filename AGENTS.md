# AGENTS.md

## Installing AI Work System (AIWS)

This section applies **only** when the user asks you to install, update, repair or verify AIWS
("install AIWS", "instalá aiws", "instalame aiws, la última versión", or the former names: "install AIEWS", "instalá aiews", …). Then follow [INSTALL.md](INSTALL.md), the runbook: its
core is one command, `python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiws_setup.py install` (the wrapper keeps open Codex sessions working and is a no-op otherwise; INSTALL.md explains). Run `plan` first and ask
the user, in one message, only what the plan cannot decide: which Orca bot becomes their
Head of Engineering (always asked when Orca has bots), consent for any REPOINT, and whether you may run live
checks. Finish by handing them the "Steps only you can do" and "How to check" lists. If they ask only to
verify, run `verify` (never `install`), as INSTALL.md describes.

This does not change how agents develop in this repository: development work follows `project/`,
the [AIWS instructions](worker/aiws-worker.md) and the usual repository rules.

Every agent error becomes a failing test first, then the fix: for example `test_a_0_9_install_stops_the_wrapper_before_its_scratch_or_staging` in [tools/test_retain_previous_plugins.py](tools/test_retain_previous_plugins.py).
