# Production and QA

## Production contract

The Worker builds an editable deck in the requested format, keeping text and charts editable unless the brief grants an exception, with repository or environment tooling. Render the delivered file itself, not an intermediate.

If rendering is unavailable, report visual QA as NOT PERFORMED and what was verified instead. A partial render covers only the slides rendered; say which.

## Production budget

Depth follows deadline, stakes, baseline quality, and source volume. The brief states the production constraint; if it is missing and effort-changing, ask. There are no permanent effort modes. Do not spend premium effort on an urgent deck unless authorized; when the baseline is strong, change only what evidence shows will improve it.

## Bounded passes

The passes are conceptual, not a numeric mandate.

- **Pass 0:** content and structural composition on the declared grid; check storyline and anchors before styling.
- **Pass 1:** the full visual build.
- **Pass 2:** render QA across the four layers, then fix specific observable defects.
- **Pass 3:** only if Pass 2 reveals material remaining defects.

Re-render and re-inspect the slides a fix touched; a shared master or component change touches every slide using it. Do not regenerate or polish unaffected slides. Stop when the criteria pass or further improvement is immaterial, reporting remaining minor defects.

## QA layers

Run these as distinct checks; a pass in one says nothing about another.

**A. Factual and information QA.** Check claims, figures, required copy, omissions, and source fidelity against the content inventory. In a redesign, compare each slide's text and notes with the source and account for slide count and each transformation.

**B. Geometry QA.** Check that the intended geometry was executed, measuring it from the file or the render rather than judging by eye: edges, centers, gaps, and sizes meant to match do; safe margins hold and nothing is clipped, overflowing, or off the slide; the composition follows its declared grid and anchors.

Geometry QA does not mean centering everything. An asymmetric layout passes when its declared anchors hold and fails when they do not.

**C. Visual and cognitive QA.** Check focal point, hierarchy, grouping, balance, negative space, contrast and readability at the intended size, density for the delivery mode, and whether decoration competes with information. Review slides at full size and the whole sequence together (a contact sheet or equivalent) for repetition, rhythm, and consistent recurring elements.

**D. Render and target-application QA.** Record the renderer. Verify the font actually used when it matters and record substitutions and artifacts; do not mistake a renderer artifact for a design defect or the reverse. A substitution is material when it changes fit, hierarchy, or brand recognition: re-check overflow and clipping under it and report the deviation, not a pass. When stakes justify it, request a final inspection in the target application, and say when that has not happened.

Editability is the default: verify proportionally that text, charts, and shapes are native and no slide is flattened into a picture, unless the brief grants an exception; a short deadline reduces depth, not the requirement. When the brief requires them, also verify in the file package, not the render: **offline** (no external links or linked media, assets bundled, fonts embedded where format and licence permit, otherwise reported as dependencies; this constrains the delivered file, not how resources are obtained); **assets and fonts** (each specified font and external asset present, or its absence reported). Write a new file; never overwrite the source.

## Observable failure modes

| Failure | How it shows |
|---|---|
| Mechanical repetition | One composition recurs across slides with different beats, without content reason |
| Unsupported or fake precision | A figure or claim lacks a source or exceeds its source's precision |
| Decoration replacing information | Icons or ornament stand where a fact, label, or data belongs |
| Density mismatched to mode | A speaker-led slide needs reading, or a read-ahead slide cannot stand alone |
| Brand color without hierarchy | Identity colors applied evenly, so nothing signals priority or meaning |
| Misaligned geometry | Measured anchors, gaps, or sizes differ from the declared intent (see B) |
| Overflow | Content runs beyond its container |
| Clipping | Content is cut at an edge |
| Overlap | Elements collide, hiding or crowding one another |
| Off-slide objects | An object sits outside the visible slide |
| Low contrast or unreadable | Text or marks are unreadable at the intended viewing size |
| Material font substitution | The rendered font differs from the specified one and changes fit or look (see D) |
| Information loss in redesign | A source fact, figure, caveat, note, or required text is missing or altered |

A motif (gradients, symmetry, pills, glows) is a failure only through a failure above.

## Worker report

The Worker reports what was built and where; the grid; passes and slides inspected; each QA layer's result; defects fixed and remaining; deviations; skipped checks, including NOT PERFORMED render QA; renderer and substitutions; and information moved, merged, or dropped.

## Global verification

The Orchestrator does not accept on the Worker's report alone. It inspects the rendered slides against the plan and criteria, confirms preservation, sourced figures, geometry, and density, reviews deviations, and returns defects as specific and observable.

For essential charts, plan an accessible equivalent in the delivered format: convey the finding and relevant values in surrounding text or a usable data table, and use labels as well as color. Inspect the exported artifact and its target application before claiming accessibility. [W3C guidance on complex images](https://www.w3.org/WAI/tutorials/images/complex/) is a web-specific reference; its implementation details do not automatically transfer to every deck format.
