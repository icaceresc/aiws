// AIEWS Project Persistence for OpenCode (V2 Effect plugin). Thin adapter: all logic lives in the shared
// read-only core ../hooks/aiews_continuity.py (installed as <opencode config>/aiews-continuity/hooks/). It injects
// the active mission once per session and, when a new user turn starts, the VERIFY findings left by the previous
// turn (OpenCode exposes no verified turn-end injection). Silent without an active plan; fails open.
import { Plugin } from "@opencode/plugin/effect"
import { Effect } from "effect"
import { execFileSync } from "node:child_process"
import { existsSync } from "node:fs"
import { fileURLToPath } from "node:url"

const candidates = ["../aiews-continuity/hooks/aiews_continuity.py", "../hooks/aiews_continuity.py"]
  .map((rel) => fileURLToPath(new URL(rel, import.meta.url)))
const CORE = candidates.find((path) => existsSync(path))

function core(event, cwd) {
  if (!CORE) return ""
  try {
    const out = execFileSync("python", ["-B", CORE, event, "--runtime", "opencode"], {
      input: JSON.stringify({ cwd }), encoding: "utf8", timeout: 15000, windowsHide: true,
    }).trim()
    if (!out) return ""
    const data = JSON.parse(out)
    return (event === "session-start" ? data?.hookSpecificOutput?.additionalContext : data?.reason) || ""
  } catch {
    return ""
  }
}

export default Plugin.define({
  id: "aiews-continuity",
  effect: (ctx) => Effect.gen(function* () {
    const cwd = ctx.location?.directory || process.cwd()
    const sessions = new Map() // sessionID -> { start, turns, verify, warned }
    yield* ctx.session.hook("context", (event) => Effect.sync(() => {
      const key = event?.sessionID || "default"
      let state = sessions.get(key)
      if (!state) {
        state = { start: core("session-start", cwd), turns: -1, verify: "", warned: new Set() }
        sessions.set(key, state)
      }
      const users = (event?.messages || []).filter((m) => (m?.role || m?.info?.role) === "user").length
      if (users !== state.turns) {
        state.turns = users
        state.verify = ""
        if (users > 1) {
          const text = core("stop", cwd)
          const marker = (text.match(/AIEWS-VERIFY [0-9a-f]{12}/) || [""])[0]
          if (text && !state.warned.has(marker)) {
            state.warned.add(marker)
            state.verify = text
          }
        }
      }
      for (const text of [state.start, state.verify]) {
        if (text) event.system.push({ type: "text", text })
      }
    }))
  }),
})
