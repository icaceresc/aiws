# Render QA and Failure Modes

## Production contract

The Worker builds an editable deck in the requested format, keeps text and charts editable rather than flattening them into images unless the brief says otherwise, and uses repository or environment tooling. It renders every slide to images, reads the images, fixes bounded defects, and renders again after fixes. Source validity, a successful export, or a clean file open is not visual QA.

If rendering is unavailable, report visual QA as NOT PERFORMED and say what was verified instead. Never state or imply render QA that did not happen. A partial render covers only the slides actually rendered; say which.

## Observable failure modes

Check for failures that can be seen or counted, not for taste.

| Failure | How it shows |
|---|---|
| Mechanical repetition | The same composition or card grid recurs across slides whose roles differ, with no reason from content |
| Unsupported or fake precision | A figure, percentage, or claim has no source in the evidence, or carries more precision than its source |
| Decoration replacing information | Icons or ornament occupy the place where a fact, label, or data belongs |
| Density mismatched to mode | A speaker-led slide needs reading to be understood, or a read-ahead slide cannot stand alone |
| Brand color without hierarchy | Identity colors are applied evenly, so nothing signals priority or meaning |
| Overflow | Text or content runs beyond its container |
| Clipping | Content is cut at a container or slide edge |
| Overlap | Elements collide so one hides or crowds another |
| Off-slide objects | An object sits outside the visible slide |
| Low contrast or unreadable | Text or marks cannot be read at the intended viewing size |
| Material font substitution | A render uses a different font from the specified one in a way that changes appearance or layout |
| Information loss in redesign | A fact, figure, caveat, or required text from the source is missing or altered |

A motif such as gradients, symmetry, pills, or glows is not a failure in itself. It becomes one only through a failure above.

## Fonts and render differences

Record any font or render substitution. A substitution is material when it changes fit, hierarchy, or brand recognition; then re-check overflow and clipping under the substitute and report the deviation. Do not hide a substitution behind a pass.

## Redesign and information preservation

Before changing existing material, inventory its factual content: figures, units, dates, claims, legal or compliance copy, footnotes, sources, and any required wording. After redesign, compare against that inventory. Composition, order, and grouping may change. Facts, figures, and required copy may not change silently, and a material omission goes to the Human or Orchestrator as a gate with what is lost and why. If content moves to speaker notes or an appendix, say so.

## Worker report

The Worker reports: what was built and where; which slides were rendered and inspected; defects found and fixed; remaining defects; deviations from the brief and why; skipped checks, including any NOT PERFORMED render QA; font or render substitutions; and any information the redesign moved, merged, or dropped. Keep facts separate from inference.

## Global verification

The Orchestrator does not accept on the Worker's report alone. It inspects the rendered slides, compares them with the slide plan and acceptance criteria, confirms factual preservation and the absence of unsupported figures, checks that delivery-mode density holds, and reviews the deviations. It requests Human acceptance when stakes, external delivery, or a material omission justify it, and sends a defective deck back with specific, observable defects rather than a vague request to improve.
