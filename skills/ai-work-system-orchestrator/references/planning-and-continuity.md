# Planning and Continuity

## Choose the right amount of planning

Use ephemeral planning for self-contained work that can conclude in the current interaction without durable dependencies. Use persistent project control only when continuity, surviving decisions or gates, multi-phase dependencies, or reconstruction cost make it materially valuable. Do not create a durable plan just in case.

One persistent plan represents one finite mission, not a project-wide backlog. It owns the mission objective, bounded phases, state, gates, out-of-scope boundaries, one next task, and explicit completion criteria. Each plan item must be necessary to reach the active DONE; a future idea, optional improvement, or desire not to lose an idea is not sufficient.

## Project control

When the project uses control files, keep mutable project state in its owner repository: a reconstructive context declares the active plan, and the active plan declares its finite mission. Reconstruct a new session from the context, the referenced active plan, and only the owner sources necessary for the next task; never treat chat history as the source of truth.

Update the plan at meaningful phase closure, not after every micro-step. If material new evidence invalidates the mission, stop for a gate rather than silently rewriting scope. A closed plan is marked completed and the context returns to no active plan.

## Finite closure

When all completion criteria are met, close the mission explicitly. Do not add review, triage, parking, roadmap, or future-work phases after DONE. A future possibility can be preserved outside the plan only when it has a justified owner; it authorizes no work and requires a later explicit decision to become a mission.
