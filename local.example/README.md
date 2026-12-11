# Local overlay (template)

The repository is agnostic: it holds no personal data and no deployment-specific configuration. What belongs to
one owner or one workstation lives in `local/` at the repository root, which Git ignores (`.gitignore`: `/local/`)
and which never leaves the machine.

This folder is the versioned template. To start your overlay, copy it:

```text
cp -r local.example local          # PowerShell: Copy-Item -Recurse local.example local
```

| File in `local/` | What goes there | Used by |
|---|---|---|
| `private-terms.txt` | One private term per line: names of people, companies or clients, user names, hostnames, personal emails, anything that must never be committed. Case does not matter; `#` starts a comment. | `python -B tools/check_private_terms.py` (HEAD) and `--history` (every commit and tag) |
| `deployment.md` | Your own deployment notes: which Orca bot is your Strategic Companion, your workstations, local paths, Orca repository ids, where your backups are. | You and your agents, as private context |

Rules:

- Run `python -B tools/check_private_terms.py --history --require` before publishing or pushing anything you are unsure of.
  It prints only file paths and commit ids, never the terms; exit 1 means something must be replaced first.
- Write placeholders in versioned files: `C:\Users\<user>\...`, `~/.aiews`, `<bot>`, `ExampleCo`, `User A`.
- AIWS itself reads nothing from `local/`: installing, updating and verifying work the same with or without it.
