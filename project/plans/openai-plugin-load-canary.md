# OpenAI Plugin load-path canary

Status: completed

## Objective

Build an ephemeral diagnostic-only OpenAI Plugin ZIP that verifies the installed
Orchestrator SKILL body and a required supporting reference are loaded by Chat
and Work.

## Boundaries

- Build the normal OpenAI Plugin first and preserve all portable owners.
- Make diagnostic changes only in `dist/diagnostic/ai-work-system-canary/` and
  its ZIP.
- Do not commit the generated canary.

## Completion criteria

- Normal artifact build and SHA-256 recorded.
- Canary has the requested identity, SKILL marker, and reference token only.
- Package layout, allowed differences, ZIP parsing, and clean tracked source
  state are verified.
- This plan is closed and `project/context.md` returns to `active_plan: none`.

## Closure

Completed locally on the required baseline. The normal plugin matched its
expected deterministic SHA-256 and the diagnostic package passed layout,
content-difference, ZIP, and tracked-source checks.
