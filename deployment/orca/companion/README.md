# Strategic Companion in Orca

The Strategic Companion is the Orca bot that works above the Project Orchestrators: it matures the Human's ideas, writes the Job Packet, puts decisions on items, delegates one Orchestrator per mission, answers its gates and reviews its reports. It is a **profile, not an identity**: the bot's name, personality and settings stay yours. The contract is [strategic-companion.md](../../../skills/aiews-orchestration/references/strategic-companion.md); this page is how a bot adopts it.

## Adopt it in an existing bot

1. Install AIEWS first, so the bot's agent loads the Skills and Worker Core ([INSTALL.md](../../../INSTALL.md)).
2. Open `~/.orca/bots/<name>/SOUL.md` and paste the block from [SOUL-block.md](SOUL-block.md) at the end. Orca owns `AGENTS.md`, `CLAUDE.md` and `bot.json`: leave them alone.
3. Keep `job-packet-template.md` where the bot can read it (this repository, or a copy in the bot's folder), and point the block at it if you move it.
4. Ask the bot to restate its role and how it routes in its own words. That is the check.

Bot templates (`orca bot create --template`) are built into Orca; there are no user- or repository-defined templates, so the SOUL block is the adoption path.

## Or offer a new bot

From a bot's chat (it needs your press on Create):

```text
orca bot create --offer --name <name> --purpose "Strategic Companion for AIEWS missions" \
  --watches "my ideas and the missions' reports" --does "writes Job Packets, delegates one Orchestrator per mission, answers gates" \
  --reports "short results with evidence and the decisions that are mine"
```

Then paste the SOUL block into the new bot. It starts by reading and reporting only.

## A mission, end to end

1. You discuss an idea with the bot. It writes the Job Packet from [job-packet-template.md](job-packet-template.md) and puts it on an item.
2. Each decision is an item with Needs-you buttons (options and a recommendation). Your answer returns to the bot as item mail.
3. After your GO the bot starts one Project Orchestrator, linked to the item, routed by the [Smart Routing table](../smart-routing.md).
4. The Orchestrator plans, spawns Workers and verifies ([loop](../../../skills/aiews-orchestration/references/orca-loop.md)). Its gate questions go to the bot, which answers within the Job Packet or escalates to you.
5. The Orchestrator finishes with one `worker_done`. The bot checks the evidence, reports to you, and closes or cancels the item.

You decide and are responsible; the bot never executes the work and never accepts a report as proof.
