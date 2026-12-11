# Integrations

AIWS itself does not depend on any one agent-development environment (ADE). Everything that only works with a specific ADE lives here, one folder per ADE, so another can sit beside it.

| Folder | ADE | What it holds |
|---|---|---|
| [`orca/`](orca/README.md) | [Orca](https://github.com/stablyai/orca) | Head of Engineering profile and SOUL block, Smart Routing table, requests to Orca, templates for the packet and the reviewer brief |

To add another ADE, create `integrations/<name>/` with its own `README.md`; nothing outside that folder should need to change except an explicit hook in `deployment/setup`.
