# AIWS plugin distributions

`plugin.json` owns shared identity/version metadata, not an installable generic
distribution. Existing targets are Codex and Claude Code; Antigravity
is a project-local distribution (the ChatGPT channel was retired in 0.9.300). All copy the same ten canonical Skills and any references without
rewriting their behavior. Worker Core remains a separate native-instruction installation.

```powershell
python -B tools/build_codex_plugin.py
python -B tools/build_claude_plugin.py
python -B tools/verify_plugin_packages.py
python -B tools/build_antigravity_distribution.py
python -B tools/test_antigravity_distribution.py
```

Codex output: `dist/codex/aiws.zip`; the local Codex marketplace uses `dist/codex/aiws`.
Claude output: `dist/claude/aiws.zip`, with a native manifest at
`.claude-plugin/plugin.json`, plus a local marketplace under `dist/claude/`.
Catalogs stay outside the one-plugin ZIPs.

Builds are reproducible across Windows and Linux: `.gitattributes` keeps text files
LF in every checkout, and the builders refuse any copied package input other than
PNG that contains CR bytes. A checkout created before 0.8.0 with `core.autocrlf=true`
keeps CRLF in files that did not change. Prefer a fresh clone; otherwise commit or
stash every local change first, because the following discards uncommitted work:
`git rm -r -q --cached .` then `git reset --hard`.

The [Antigravity distribution](../deployment/antigravity/README.md) uses the native
`.agents/skills/` layout and the same canonical sources.

## Project Persistence plugin

`python -B tools/build_continuity_plugin.py` builds `dist/continuity/aiws-continuity.zip` from
`deployment/continuity/aiws-continuity/`. The Claude and Codex builders place the same folder beside
`aiws` in their local marketplaces (`dist/claude/aiws-continuity`, `dist/codex/aiws-continuity`);
the one-plugin ZIPs contain no hooks. See
[deployment/continuity/README.md](../deployment/continuity/README.md).

The display name is **AI Work System (AIWS)** and the technical identifier is `aiws` (through 0.9.203 the
identifier was `ai-work-system`; 0.9.300 renamed it and the product to AIWS, see the [release notes](RELEASE-0.9.300.md);
0.9.501 took back the name AIWS and kept the identifier, see the [release notes](RELEASE-0.9.501.md);
0.10.0 renamed every identifier to AIWS, see the [release notes](RELEASE-0.10.0.md);
0.10.1 fixed what the first day of use found, see the [release notes](RELEASE-0.10.1.md)).
Claude commands use the plugin's technical namespace; `displayName` changes
presentation, not lookup. Start a new conversation after an install/update.

## Claude Code personal installation

After building and validating the package:

```powershell
claude plugin validate --strict --json .\dist\claude\aiws
claude plugin validate --strict --json .\dist\claude
claude plugin marketplace add .\dist\claude --scope user --json
claude plugin install aiws@aiws-local --scope user --json
claude plugin list --json
claude plugin details aiws
```

Use the absolute marketplace path when running outside this checkout. Do not move
the checkout while the local marketplace uses it. A differently configured existing
`aiws-local` marketplace must be reviewed rather than overwritten. Use the client's
supported update flow for later releases; never edit an installed cache manually.
No models, account credentials, hooks or MCP servers are bundled or required.
Structural validation and component discovery do not prove actual model behavior.

The former generic builder, `distribution/agent-plugin/`, the generated
`dist/ai-work-system` outputs and the OpenAI/ChatGPT builder are retired. Their Git
history remains available. Source changes follow PR review; a local install does
not publish a release or integrate unreviewed changes into `main`.

Sources: [Codex plugins](https://developers.openai.com/plugins/build/plugins),
[Claude manifest](https://code.claude.com/docs/en/plugins-reference),
[Claude marketplaces](https://code.claude.com/docs/en/plugin-marketplaces).
