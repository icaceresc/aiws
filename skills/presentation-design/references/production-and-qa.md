# Production and QA

## Production contract

The Worker builds an editable deck in the requested format, keeps text and charts editable unless the brief says otherwise, and uses repository or environment tooling. A successful export or clean file open is not visual QA.

If rendering is unavailable, report visual QA as NOT PERFORMED and say what was verified instead. A partial render covers only the slides rendered; say which.

## Production budget

Depth follows the deadline, available production time, stakes, baseline quality, and amount of source material. The brief states the production constraint when material; if it is missing and would change the effort, ask. There are no permanent effort modes.

Do not spend premium-deck effort on an urgent deck unless authorized. When the baseline is already strong, change only what evidence shows will improve it.

## Bounded passes

The passes are conceptual, not a numeric mandate.

- **Pass 0:** content and structural composition. Place content on the declared grid with each slide's composition intent, and check storyline and anchors before styling.
- **Pass 1:** the full visual build.
- **Pass 2:** render QA across the four layers below, then fix specific observable defects.
- **Pass 3:** only when Pass 2 reveals material remaining defects.

Re-render and re-inspect the slides a fix touched; a change to a shared master or component touches every slide that uses it. Do not regenerate or polish unaffected slides. Stop when the acceptance criteria pass or further improvement is immaterial, and report remaining minor defects instead of chasing them.

## QA layers

Run these as distinct checks; a pass in one says nothing about another.

**A. Factual and information QA.** Check claims, figures, required copy, omissions, and source fidelity against the content inventory.

**B. Geometry QA.** Check that the intended geometry was executed, measuring it from the file or the render rather than judging by eye:
- edges, centers, gaps, and sizes meant to match actually match;
- safe margins hold and nothing is clipped, overflowing, or off the slide;
- the composition follows its declared grid and anchors.

Geometry QA does not mean centering everything. An asymmetric layout passes when its declared anchors hold, and fails when they do not even if it looks plausible.

**C. Visual and cognitive QA.** Check focal point, hierarchy, grouping, balance, negative space, contrast and readability at the intended size, density for the delivery mode, clutter, mechanical repetition, and whether decoration competes with information.

**D. Render and target-application QA.** Record the renderer. Verify the font actually used when it matters and record substitutions and artifacts; do not mistake a renderer artifact for a design defect, or the reverse. A substitution is material when it changes fit, hierarchy, or brand recognition: re-check overflow and clipping under the substitute and report the deviation rather than hiding it behind a pass. When stakes justify it, request a final inspection in the application the deck will be opened in, and say when that has not happened.

## Observable failure modes

Check failures that can be seen or counted, not taste.

| Failure | How it shows |
|---|---|
| Mechanical repetition | The same composition or card grid recurs across slides whose beats differ, with no reason from content |
| Unsupported or fake precision | A figure or claim lacks a source in the evidence or carries more precision than its source |
| Decoration replacing information | Icons or ornament stand where a fact, label, or data belongs |
| Density mismatched to mode | A speaker-led slide needs reading to be understood, or a read-ahead slide cannot stand alone |
| Brand color without hierarchy | Identity colors applied evenly, so nothing signals priority or meaning |
| Misaligned geometry | Measured anchors, centers, gaps, or sizes differ from the declared intent (see B) |
| Overflow | Content runs beyond its container |
| Clipping | Content is cut at an edge |
| Overlap | Elements collide, hiding or crowding one another |
| Off-slide objects | An object sits outside the visible slide |
| Low contrast or unreadable | Text or marks are unreadable at the intended viewing size |
| Material font substitution | The rendered font differs from the specified one and changes fit or appearance (see D) |
| Information loss in redesign | A source fact, figure, caveat, or required text is missing or altered |

A motif such as gradients, symmetry, pills, or glows is not a failure in itself. It becomes one only through a failure above.

## Worker report

The Worker reports: what was built and where; the grid used; passes run and slides rendered and inspected; each QA layer's result; defects found, fixed, and remaining; deviations from the brief and why; skipped checks, including any NOT PERFORMED render QA; the renderer and substitutions; and any information moved, merged, or dropped. Keep facts separate from inference.

## Global verification

The Orchestrator does not accept on the Worker's report alone. It inspects the rendered slides against the slide plan and acceptance criteria, confirms factual preservation, no unsupported figures, executed geometry, and delivery-mode density, and reviews the deviations. It requests Human acceptance when stakes, external delivery, or a material omission justify it, and returns a defective deck with specific, observable defects.
