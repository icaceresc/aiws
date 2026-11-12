# JP-AIWS-084 — 0.8.3 candidate

Status: Draft PR #16, awaiting the final Human Gate. The Human accepted Skill Engineering and the Data Analysis methodology for review; the earlier behavioral experiment remains NOT READY and does not establish a general performance gain. Merge, tag and release remain reserved to the Human.

## Product and ownership

The candidate adds Skill Engineering as a portable methodology, extends Data Analysis guidance, and presents the architecture using an editorial SVG and editable Mermaid. Diagram Design was audited and used once as an external DLC; it is not a canonical dependency. Worker Core was not modified.

## Evidence and continuity

The complete JP-084 research, original synthetic prompts and responses, protocol, independent reviews and previous plan are preserved as nine byte-verified files in the private [evidence snapshot at 2e1ac48](https://github.com/icaceresc/ai-work-system/tree/2e1ac48f789fc2017fec02b8b989f75580aee301/project/plans). The immutable commit is also retained on `evidence/aiws-084-final-evidence`. The original eight detailed evidence files were removed from the product branch only after the remote Git tree and all nine blob IDs matched. Scratch and generated distributions are not durable evidence.

- [Research and coverage](https://github.com/icaceresc/ai-work-system/blob/2e1ac48f789fc2017fec02b8b989f75580aee301/project/plans/aiws-084-research.md)
- [Protocol and observed responses](https://github.com/icaceresc/ai-work-system/blob/2e1ac48f789fc2017fec02b8b989f75580aee301/project/plans/aiws-084-evaluation.md)
- [Independent methodology review](https://github.com/icaceresc/ai-work-system/blob/2e1ac48f789fc2017fec02b8b989f75580aee301/project/plans/aiws-084-final-review.md)
- [DLC and integration review](https://github.com/icaceresc/ai-work-system/blob/2e1ac48f789fc2017fec02b8b989f75580aee301/project/plans/aiws-084-dlc-review.md)
- [DLC audit, isolated tests and runtime discovery reports](https://github.com/icaceresc/ai-work-system/tree/0b30fb63dd04a1cf7314385809c08cd2ed626e45/project/evidence/aiws-084) — four additional reports preserved byte-for-byte and verified against the remote tree.

## Verification and known limits

The 0.8.3 candidate passed package parity, six existing Skill validators and the Skill creator's validator. In a disposable checkout with TEMP outside that checkout but within the approved workspace, the unmodified Antigravity distribution test and all 32 setup tests passed; setup passed three runs. A previously intermittent Windows permission error did not recur; its cause is unknown.

In new Antigravity 1.5.6 sessions, project-local `skill-engineering` was discovered and read with `data-analysis` as positive control. Claude Code strictly validated the plugin and registered seven Skills, but the isolated model session lacked login. OpenCode's model session hit HTTP 429; a standalone catalog query was inconclusive. These results do not prove discovery in all runtimes. Antigravity used the OS keyring indirectly; credential files were not copied.

The previous run sent README content to GitHub's Markdown API despite a no-remote-rendering constraint; OpenCode also observed real user Skill directories despite a redirected test profile. Those boundary incidents and earlier temporary-write incidents remain documented in the evidence snapshot. No customer data or credentials were published.

## Final gate

The README now leads with the architecture SVG and retains the Mission Flow and technical Mermaid. The SVG and Mermaid use the same relationships: Human authorizes orchestration; Skills advise orchestration and Workers; orchestration may use optional DLC and delegate to Workers; DLC assists Workers; Workers are guided by the Worker Core and Environment Adapter. The components do not imply a mandatory execution sequence.

The coordinator inspected a local README-style preview in Chromium at 1280px and 390px viewports: the complete SVG was visible without horizontal overflow, with larger primary labels than the prior version. This is an expert visual inspection of a local preview, not a user study or proof of every browser's rendering. SVG geometry and offline-content checks, package parity, Data Analysis and Orchestrator structural validators passed locally. CI and the real GitHub presentation must be checked against the final PR commit.

The Human decides integration and publication; do not merge, tag or release as part of this mission.
