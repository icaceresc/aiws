# OpenAI reference-routing canary

Status: completed

## Objective

Build an ephemeral diagnostic-only OpenAI Plugin package that observes whether
the Orchestrator naturally loads the appropriate progressive-disclosure
reference for distinct tasks, without forcing any reference from `SKILL.md`.

## Boundaries

- Preserve all tracked portable sources, builders, and existing package owners.
- Build the normal OpenAI Plugin from the validated source first.
- Restrict diagnostic differences to `dist/diagnostic/**`.
- Do not commit.

## Completion criteria

- `dist/diagnostic/ai-work-system-routing-canary.zip` has the requested
  identity, SKILL marker, and four reference-specific routing markers.
- The packaged SKILL has no diagnostic instruction that forces a reference read.
- Normal and diagnostic packages, ZIP layout, exact allowed differences, and
  tracked-source cleanliness are verified.
- This plan is explicitly closed and `project/context.md` returns to
  `active_plan: none`.

## Closure

Completed locally on baseline `674ac4eef4ab5a44b3d6266af00cda1aa4ca563c`.
The normal OpenAI Plugin rebuilt at
`dc311a34c751d1ea1af5da4ca936498e30339ba662ccb30819bd869812cce786`.
The routing canary ZIP was built at
`f867162c5729bdbd91702f51e3799fa7f3c8e94eaaa7c6275db5f3c0f5609a66`.
Exact-difference, marker placement, ZIP layout, and tracked-source checks
passed; no commit was created.
