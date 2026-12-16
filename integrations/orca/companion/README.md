# Head of Engineering in Orca

The Head of Engineering is the Orca bot that works above the delegates: it matures the Human's ideas, writes the task prompt, puts decisions on items, delegates under the fast-lane rule, answers gates and reviews reports. It is a **profile, not an identity**: the bot's name, personality and settings stay yours. The contract is [AIWS Orchestration](../../../skills/aiws-orchestration/SKILL.md); this page is how a bot adopts it.

## Adopt it in an existing bot

Let setup do it: ask your agent to "Install AIWS" and choose the bot when it asks, or run it yourself:

```text
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiws_setup.py install --orca-bot <name>
```

Setup lists your bots (`orca bot list`); you always choose which one becomes the Head of Engineering, since it changes how that bot works, and setup writes to a bot only with `--orca-bot <name>` (`none` skips it); keep that bot idle (no chat running) during the install, because setup rechecks `SOUL.md` right before replacing it and refuses if it changed. It installs [SOUL-block.md](SOUL-block.md) into `~/.orca/bots/<name>/SOUL.md` between the markers `<!-- BEGIN AIWS Head of Engineering <version> (managed by AIWS setup; edit outside these markers) -->` and `<!-- END AIWS Head of Engineering -->`, after backing up `SOUL.md`. A later `install` updates the block in place, `verify` checks it matches the installed version, and `rollback` removes exactly that block and leaves the rest of `SOUL.md`. Each bot is checked as `orca-head-of-engineering:<bot folder>`. If you edit inside the markers, if an unmarked `## AIWS Head of Engineering` section differs from the official block, or if the official block was pasted more than once without markers, setup reports a CONFLICT and leaves it alone; so it does for a name that matches more than one bot folder. If `orca bot list` fails (for example, Orca is not running), setup reads the bot folders instead and says so. It never touches `MEMORY.md`, `AGENTS.md`, `CLAUDE.md` or `bot.json`. Details: [INSTALL.md](../../../INSTALL.md#the-orca-head-of-engineering-component).

Then keep `task-prompt-template.md` where the bot can read it (this repository, or a copy in the bot's folder), and point the block at it if you move it. Ask the bot to restate its role and how it routes in its own words. That is the check.

**Manual fallback.** Install AIWS first ([INSTALL.md](../../../INSTALL.md)), open `~/.orca/bots/<name>/SOUL.md` and paste the block from [SOUL-block.md](SOUL-block.md) at the end. Orca owns `AGENTS.md`, `CLAUDE.md` and `bot.json`: leave them alone. The next `install --orca-bot <name>` adopts a block you pasted by hand (it wraps it in the markers in place, without duplicating it).

Bot templates (`orca bot create --template`) are built into Orca; there are no user- or repository-defined templates, so the SOUL block is the adoption path.

## Or offer a new bot

From a bot's chat (it needs your press on Create):

```text
orca bot create --offer --name <name> --purpose "Head of Engineering for AIWS missions" \
  --watches "my ideas and the missions' reports" --does "writes task prompts, delegates (fast lane by default), answers gates" \
  --reports "short results with evidence and the decisions that are mine"
```

Then paste the SOUL block into the new bot. It starts by reading and reporting only.

## A mission, end to end

1. You discuss an idea with the bot. It writes the task prompt from [task-prompt-template.md](task-prompt-template.md) and puts it on an item.
2. Each decision is an item with Needs-you buttons (options and a recommendation). Your answer returns to the bot as item mail.
3. After your GO the bot starts, linked to the item and routed by the [Smart Routing guide](../smart-routing.md), the agent chosen under the fast-lane rule.
4. A delegate, when delegated, plans, decides how many Workers to spawn and verifies ([AIWS Orchestration](../../../skills/aiws-orchestration/SKILL.md) and Orca's `orchestration` skill). An independent review of another agent family is for risk only (public code, security, data, anything irreversible) and is dispatched from [reviewer-brief-template.md](reviewer-brief-template.md) (read-only, own scratch folder, exact SHA, report check first, verdict and severities). Its gate questions go to the bot, which answers within the task prompt or escalates to you.
5. The agent finishes with one `worker_done`. The bot checks the evidence, reports to you, and closes or cancels the item.

Fast lane: one agent does the task directly; a coordinating agent only for hours of work or parallel parts; independent cross-family review only for risk (public code, security, data, anything irreversible); the guard, checks, CI and the Human's decisions stay in every lane.

You decide and are responsible; the bot never executes the work and never accepts a report as proof.

Bot item commands (for a bot, from its own chat, on its own items; every text flag has a `-file` twin):
- Create and decide: `orca bot item add --title "<t>" --done-means "<d>" [--description "<md>"]`; `orca bot item set <n> --status needs-you --comment "<context>" --ask "<question>" --option "<A>" --option "<B>" --recommended <1-based>` (one `--ask` per decision; the Human's answer returns as item mail).
- Update, link and close: `orca bot item comment <n> --text "..."`; `orca bot item link <n> dispatch:<id> <PR URL>`; `orca bot item done <n>`; `orca bot item cancel <n> --reason "..."`.

## Short memory (0.9.400)

A bot reads its `MEMORY.md` at the start of every chat, so each line there is paid in every session. Keep it an
index: one line per topic (what it is, where the detail lives), details in topic files it links and reads only when
the topic comes up. Move finished missions, long histories and logs out of it; keep decisions that still bind and
pointers. The Head of Engineering block asks for this (`Short memory`); setup never edits `MEMORY.md`, so the bot (or you)
applies it. To see what a bot's memory costs, count its size: about 4 bytes per token.
