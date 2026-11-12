# Evaluation and external reuse

## Comparative evidence

Frame the decision and consequential failure modes before choosing examples. Include ordinary and difficult cases, plausible counterexamples and at least one independent case not used to adjust the candidate. Fix expected observable behavior and any material-regression rule in advance. Use the same task, inputs, model, tools, permissions and session conditions for each variant where possible; disclose differences. Keep evaluator instructions and expected answers away from the answering agent. Preserve raw responses and blind labels when feasible.

Evaluate whether the candidate changes a consequential decision, fixes a material error or improves a real artifact without introducing dangerous regressions. Compare clarity and added context burden as well. If results are mixed, equivalent or too sparse, say so; absence of a demonstrated effect in a few cases is not proof of no value. A new shared methodology may instead be justified through an explicit ownership review and practical demonstration, without claiming a measured general improvement. Do not repeatedly adjust cases, criteria or candidates until a favorable result appears; respect the mission's correction limit.

## Create, improve, reuse or reject

Inventory what the capability actually does, its provenance, license, maintenance and supported runtimes. Compare it to existing owners and the concrete use case. Inspect instructions, executable code, dependencies, permissions, network destinations and data exposure before recommending any execution or installation. Distinguish observed compatibility from claims, and account for maintenance and lock-in. Unknown provenance or permissions constrain the recommendation; do not infer safety from popularity.

- **Direct:** the task is one-off or ordinary capability already suffices.
- **Improve:** an existing owner has a demonstrated gap and the new guidance fits its responsibility.
- **Reuse externally:** a maintained, compatible external capability provides the needed value with acceptable reviewed risk; invoke it only under the applicable authorization. It need not become canonical or permanent.
- **Create:** recurring specialist decisions have a distinct owner, portable value and no adequate existing option; explain the incremental benefit.
- **Reject or defer:** value, licensing, compatibility, maintenance or risk cannot be established sufficiently for the use.

Record alternatives, evidence, unknowns, costs and the authority for adoption. A reference or recommendation is not authorization to install, execute, transmit data or add a dependency.

## Authoring references

- [Agent Skills specification](https://agentskills.io/specification): portable structure and frontmatter; check target runtime support separately.
- [Anthropic Skill authoring practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices): progressive disclosure and scenario-based evaluation; runtime-specific guidance is contextual.
- [OpenAI Skill evaluations](https://developers.openai.com/blog/eval-skills): baseline comparison and observable agent behavior.
