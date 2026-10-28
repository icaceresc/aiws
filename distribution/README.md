# A.I.W.S. plugin distributions

`plugin.json` owns shared identity/version metadata, not an installable generic
distribution. The only supported targets are OpenAI (ChatGPT and Codex) and Claude
Code. Both copy the same four canonical Skills, the Data Analysis candidate Skill,
and their references without rewriting their behavior. Worker Core remains a separate native-instruction installation.

```powershell
python -B tools/build_openai_plugin.py
python -B tools/build_claude_plugin.py
python -B tools/verify_plugin_packages.py
```

OpenAI output: `dist/openai/ai-work-system.zip`. Upload that archive in ChatGPT;
the local Codex marketplace continues to use `dist/openai/ai-work-system`.
Claude output: `dist/claude/ai-work-system.zip`, with a native manifest at
`.claude-plugin/plugin.json`, plus a local marketplace under `dist/claude/`.
Catalogs stay outside the one-plugin ZIPs.

The display name is **A.I.W.S.** in both target manifests. The technical identifier
remains `ai-work-system` to preserve existing installations and command namespaces.
In ChatGPT, select **A.I.W.S.** from the `@` picker after import; exact mention
rendering is controlled by ChatGPT and is not proven by package validation.
Claude commands retain their technical plugin namespace; `displayName` changes
presentation, not lookup. Start a new conversation after an install/update.

## Claude Code personal installation

After building and validating the candidate:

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
not publish a release to ChatGPT or integrate the candidate into `main`.

Sources: [OpenAI packaging](https://developers.openai.com/plugins/build/plugins),
[Claude manifest](https://code.claude.com/docs/en/plugins-reference),
[Claude marketplaces](https://code.claude.com/docs/en/plugin-marketplaces).
