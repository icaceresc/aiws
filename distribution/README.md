# A.I.W.S. plugin distributions

`plugin.json` owns shared identity/version metadata, not an installable generic
distribution. Existing targets are OpenAI (ChatGPT and Codex) and Claude
Code; OpenCode and Antigravity are project-local distributions. All copy the same ten canonical Skills and any references without
rewriting their behavior. Worker Core remains a separate native-instruction installation.

```powershell
python -B tools/build_openai_plugin.py
python -B tools/build_claude_plugin.py
python -B tools/verify_plugin_packages.py
python -B tools/build_opencode_distribution.py
python -B tools/test_opencode_distribution.py
python -B tools/build_antigravity_distribution.py
python -B tools/test_antigravity_distribution.py
```

OpenAI output: `dist/openai/ai-work-system.zip`. Upload that archive in ChatGPT;
the local Codex marketplace continues to use `dist/openai/ai-work-system`.
Claude output: `dist/claude/ai-work-system.zip`, with a native manifest at
`.claude-plugin/plugin.json`, plus a local marketplace under `dist/claude/`.
Catalogs stay outside the one-plugin ZIPs.

Builds are reproducible across Windows and Linux: `.gitattributes` keeps text files
LF in every checkout, and the builders refuse any copied package input other than
PNG that contains CR bytes. A checkout created before 0.8.0 with `core.autocrlf=true`
keeps CRLF in files that did not change. Prefer a fresh clone; otherwise commit or
stash every local change first, because the following discards uncommitted work:
`git rm -r -q --cached .` then `git reset --hard`.

The [Antigravity distribution](../deployment/antigravity/README.md) uses the native
`.agents/skills/` layout and the same canonical sources. OpenCode uses `.opencode/skills/`.

## Project Persistence plugin

`python -B tools/build_continuity_plugin.py` builds `dist/continuity/aiws-continuity.zip` from
`deployment/continuity/aiws-continuity/`. The Claude and OpenAI builders place the same folder beside
`ai-work-system` in their local marketplaces (`dist/claude/aiws-continuity`, `dist/openai/aiws-continuity`);
the one-plugin ZIPs, including the ChatGPT upload, contain no hooks. See
[deployment/continuity/README.md](../deployment/continuity/README.md).

## OpenCode project-local distribution

The OpenCode archive `dist/opencode/ai-work-system.zip` contains only the ten
canonical Skill directories and any references under `.opencode/skills/`. It has no
plugin manifest, executable plugin, Worker Core or credentials. The builder refuses
to replace an existing archive; review and remove the prior generated archive before
rebuilding. The OpenCode builder and test have run successfully with Python 3.9.13
and 3.13.9; the repository CI uses Python 3.13.11. Other Python versions have not
been verified.

To install in a project, inspect the archive and existing `.opencode/skills/`
first. If any of the ten IDs already exists there or in another discovered source,
resolve ownership and precedence before installing; do not overwrite unknown content.
Extract the archive at the project root and start a fresh OpenCode session. To update,
compare each existing AIWS Skill with the previous verified package, preserve local
changes, then replace only the owned directories with the new package; for a 0.8.3 upgrade, verify and remove the old `ai-work-system-orchestrator`, `model-development`, and `semantic-data-dictionary` directories after preserving local changes. To
uninstall, remove only those ten directories after checking for local changes; keep
other Skills and configuration. No global configuration is changed by this package.

An earlier 0.9 candidate used the IDs `development`, `infrastructure` and `cybersecurity`.
Inspect and preserve user changes before removing those owned directories during a manual
upgrade to the corresponding `aiws-*` IDs; unknown or modified content requires manual review.

V1 and V2 both document project-local `.opencode/skills/` discovery. V1 requires
frontmatter names to match directories; V2 derives IDs from paths and resolves
duplicates by precedence. Structural checks do not prove model invocation or skill
loading. OpenCode 2.2.5 discovered all five project-local IDs after initialization;
one supervised A0 run loaded the Orchestrator with `skill` and read a reference.
This does not verify every Skill or runtime. Consult [V1 Skills](https://opencode.ai/docs/skills) and [V2 Skills](https://opencode.ai/v2/docs/skills) for the runtime in use.

The display name is **A.I.W.S.** in both target manifests. The technical identifier
remains `ai-work-system` to preserve existing installations and command namespaces.
In ChatGPT, select **A.I.W.S.** from the `@` picker after import; exact mention
rendering is controlled by ChatGPT and is not proven by package validation.
Claude commands retain their technical plugin namespace; `displayName` changes
presentation, not lookup. Start a new conversation after an install/update.

## Claude Code personal installation

After building and validating the package:

```powershell
claude plugin validate --strict --json .\dist\claude\ai-work-system
claude plugin validate --strict --json .\dist\claude
claude plugin marketplace add .\dist\claude --scope user --json
claude plugin install ai-work-system@aiws-local --scope user --json
claude plugin list --json
claude plugin details ai-work-system
```

Use the absolute marketplace path when running outside this checkout. Do not move
the checkout while the local marketplace uses it. A differently configured existing
`aiws-local` marketplace must be reviewed rather than overwritten. Use the client's
supported update flow for later releases; never edit an installed cache manually.
No models, account credentials, hooks or MCP servers are bundled or required.
Structural validation and component discovery do not prove actual model behavior.

The former generic builder, `distribution/agent-plugin/`, and the active generated
`dist/ai-work-system` / `dist/ai-work-system.zip` outputs are retired. Their Git
history remains available. Source changes follow PR review; a local install does
not publish a release to ChatGPT or integrate unreviewed changes into `main`.

Sources: [OpenAI packaging](https://developers.openai.com/plugins/build/plugins),
[Claude manifest](https://code.claude.com/docs/en/plugins-reference),
[Claude marketplaces](https://code.claude.com/docs/en/plugin-marketplaces).
