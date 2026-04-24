# Next Phase Plan

## 1. Executive Summary

The core Simulation Layer is complete for its intended bounded scope. The next phase should **not** add more simulation depth by default. Repo truth supports a different conclusion:

- the system is already strong at bounded evaluation, structured outputs, calibration, and cross-run comparison
- the system is weaker at **default-path clarity**, **packet authoring ease**, **human-first output design**, and **explicit agent contracts**
- the current surface is usable, but it is still more **artifact-first** than **operator-first**

The highest-ROI next phase is therefore:

1. establish **one canonical operator path**
2. establish **one canonical agent path**
3. simplify the default experience without breaking the stable artifact boundary
4. make packet authoring much easier
5. prove usefulness through a narrow real-world calibration pilot

The right next phase belongs primarily to:

- output/report formatting
- scenario generation and input UX
- docs/runbook quality
- Mission Control consumption polish
- calibration process and real-use validation

It should **not** widen autonomy, absorb adjacent systems into the core package, or introduce more world/society complexity as the default direction.

Canonical next-phase output decisions:

- `operator_brief.json` should be the canonical human-facing summary artifact
- `operator_brief.md` should be a rendered convenience view derived from the same underlying summary object
- `agent_decision_contract.json` should be the canonical machine-facing decision contract

## 2. Current Repo Truth

### 2.1 What the product is today

The repository currently implements a bounded copied-state decision-support system with:

- `v0` branch comparison complete
- `v1` role and environment modeling complete
- bounded `v2` external actor and actor-society modeling complete
- deterministic shadow traces, bounded divergence, and bounded adaptive propagation complete
- calibration update/report/history flows complete
- Mission Control bundle/history/comparison/review flows complete
- adjacent bounded systems for execution handoff, learning proposals, and sandbox world runtime complete

The stable boundary remains correct and explicit:

- copied-state input only
- deterministic bounded evaluation
- structured decision-support output
- no live execution
- no task queue ownership
- no Directive Kernel mutation
- no hidden autonomy
- no Mission Control frontend replacement
- no open-ended autonomous runtime inside the core Simulation Layer

### 2.2 Current operator journey

The repo already documents a primary operator path in [README.md](/C:/Users/User/projects/simulation/README.md) and [docs/runbooks/OPERATOR_RUNBOOK.md](/C:/Users/User/projects/simulation/docs/runbooks/OPERATOR_RUNBOOK.md):

1. create a packet
2. run simulation
3. read `decision_summary.json`, `risk_review.json`, and `mission_control_bundle.json`
4. later update calibration with observed outcomes
5. generate calibration report

That means the current operator path is real and functional, but it is still split across:

- one packet-authoring step that is not especially lightweight
- one run command
- three peer-status human-facing artifacts
- several optional follow-up commands

### 2.3 Current agent journey

There is no explicit agent contract doc yet. In practice, the current agent journey is:

1. read [AGENTS.md](/C:/Users/User/projects/simulation/AGENTS.md), [README.md](/C:/Users/User/projects/simulation/README.md), and [docs/runbooks/OPERATOR_RUNBOOK.md](/C:/Users/User/projects/simulation/docs/runbooks/OPERATOR_RUNBOOK.md)
2. inspect canonical modules under:
   - [simulation_layer/contracts](/C:/Users/User/projects/simulation/simulation_layer/contracts)
   - [simulation_layer/modeling](/C:/Users/User/projects/simulation/simulation_layer/modeling)
   - [simulation_layer/scoring](/C:/Users/User/projects/simulation/simulation_layer/scoring)
   - [simulation_layer/outputs](/C:/Users/User/projects/simulation/simulation_layer/outputs)
   - [simulation_layer/io](/C:/Users/User/projects/simulation/simulation_layer/io)
   - [simulation_layer/examples](/C:/Users/User/projects/simulation/simulation_layer/examples)
   - [simulation_layer/calibration](/C:/Users/User/projects/simulation/simulation_layer/calibration)
3. either:
   - use the file-based CLI, or
   - build packets programmatically via contracts + scenario builder + scoring engine
4. inspect stable artifacts such as:
   - `decision_summary.json`
   - `mission_control_bundle.json`
   - `calibration_report.json`
   - `decision_change_review.json`

This is workable, but implicit. The current repo does not yet present one sharply-defined “best agent workflow.”

### 2.4 Current command surface

The command surface is broad:

- `simulation_layer` CLI: 15 subcommands
- `execution_integration` CLI: 4 subcommands
- `learning_pipeline` CLI: 3 subcommands
- `world_runtime` CLI: 5 subcommands

Total current CLI subcommands across the repo: **27**

This is not inherently wrong, but it does mean the repo currently presents many capabilities at once instead of one dominant default path.

### 2.5 Current artifact surface

A single core `run` currently writes these artifacts:

- `simulation_result.json`
- `compact_report.json`
- `verbose_report.json`
- `decision_summary.json`
- `risk_review.json`
- `summary.json`
- `run_lineage_index.json`
- `mission_control_bundle.json`
- optionally `calibration_records.json`

So the default run currently creates **8 artifacts** without calibration placeholders and **9 artifacts** with calibration placeholders.

If the operator also performs calibration update + reporting, that adds:

- `updated_calibration_records.json`
- `calibration_summary.json`
- `calibration_report.json`
- `calibration_follow_up.json`
- `report_summary.json`

This means the most common end-to-end happy path can easily produce **13-14 artifacts** around one real decision.

### 2.6 Does the repo already have a clear default path?

Partially, but not strongly enough.

What is already good:

- README does define a “Primary Run Path”
- the runbook gives a minimum correct flow
- `decision_summary.json`, `risk_review.json`, and `mission_control_bundle.json` are explicitly highlighted

What is still weak:

- there is no **single primary human-facing output**
- there is no explicit **single primary machine-facing output contract** for agents
- packet authoring starts from a fairly rich example rather than a minimal template
- the repo presents many equal-status outputs instead of one clear front door and several drilldowns

### 2.7 Operator-first or artifact-first?

Current repo truth says the product is still **artifact-first with operator-aware outputs**, not yet truly operator-first.

Evidence:

- the main run writes many JSON files immediately
- the human is told to open three JSON files, not one primary brief
- the best current operator artifact, `decision_summary.json`, is still a fairly detailed nested JSON structure rather than a single concise operator brief
- packet authoring starts from a large rich example packet instead of a guided minimal form

That is acceptable for a technical repo, but it is the main product usability weakness now.

## 3. What the product is already good at

The system is already strong at:

- maintaining a clean copied-state boundary
- comparing bounded scenarios under explicit assumptions
- making scoring logic inspectable
- exposing role, environment, and bounded external actor effects
- preserving structured outputs suitable for Mission Control
- supporting deterministic behavior and testability
- recording calibration and comparing prediction against later outcomes
- keeping adjacent concerns separated from the core Simulation Layer
- maintaining a clear canonical internal package structure after the reorg

This means the core problem is **not** lack of capability. The core problem is **presentation, usability, and operational adoption**.

## 4. What currently weakens operator value

### 4.1 No single primary brief

The operator currently has to choose among:

- `decision_summary.json`
- `risk_review.json`
- `mission_control_bundle.json`

That is better than chaos, but still too fragmented for a default path.

### 4.2 Packet authoring is still expert-heavy

The example packet in [simulation_layer/examples/packet_examples.py](/C:/Users/User/projects/simulation/simulation_layer/examples/packet_examples.py) is rich and useful, but not minimal. It assumes a lot of structure:

- full goal packet
- kernel snapshot
- scenarios
- role projections
- environment factors
- optional external actors
- scoring framework
- run metadata and lineage

That is excellent as a full example, but heavy as the first operator entry point.

### 4.3 Too many artifacts for the default decision loop

The system writes many useful outputs, but the default run path produces more files than the most common operator need actually requires.

### 4.4 JSON is the primary human-facing medium

The current outputs are machine-safe and structured, which is good. But the default human surface is still JSON-first rather than brief-first.

### 4.5 The repo documents a path, but not a “single best path”

There is a minimum safe flow. There is not yet a dominant “this is the one thing you do first, every time” product experience.

## 5. What currently weakens agent usability

### 5.1 No explicit agent contract doc

Agents can infer the right modules and artifacts, but they currently have to deduce them from:

- README
- AGENTS
- runbook
- package structure
- tests

That is too indirect for the next phase.

### 5.2 No canonical machine-facing summary contract

Agents can read:

- `decision_summary.json`
- `mission_control_bundle.json`
- `decision_change_review.json`

But there is no explicit “primary machine contract for next action and decision consumption.”

### 5.3 Packet authoring is too implicit

Agents can author packets through the contracts and scenario builder, but there is no clear minimal authoring contract or template flow.

### 5.4 Public API is broad

[simulation_layer/__init__.py](/C:/Users/User/projects/simulation/simulation_layer/__init__.py) exposes a lazy public package surface, which is useful, but still broad. Agents would benefit from a documented canonical import policy:

- use canonical subpackages for internal repo work
- use file-based CLI and stable artifacts for external operational flows

### 5.5 Too many valid paths for reading results

Agents can consume multiple artifacts successfully, but there is no canonical “read this first, then this” machine workflow.

## 6. Highest-ROI next opportunities (ranked)

| Rank | Opportunity | Operator Value | Agent Value | Implementation Scope | Architectural Risk | Strengthens Core Product? | Judgment |
|---|---|---:|---:|---|---|---|---|
| 1 | Canonical operator brief | Very high | Medium | Low-medium | Low | Strongly yes | Best next move |
| 2 | Minimal packet mode | Very high | High | Medium | Low | Strongly yes | Best next move |
| 3 | Guided packet/template flow | Very high | High | Medium | Low | Strongly yes | Best next move |
| 4 | Output simplification / default artifact collapse | High | High | Medium | Low-medium | Yes if additive-first | Do next, carefully |
| 5 | Canonical agent contract | Medium | Very high | Low | Low | Strongly yes | Do next |
| 6 | Canonical agent workflow | Medium | Very high | Low | Low | Strongly yes | Do next |
| 7 | Real-world calibration pilot | High | Medium | Medium operational scope | Low | Strongly yes | Do next phase, not last |
| 8 | Mission Control bundle simplification | High | Medium | Medium | Low | Yes | Do after brief/contract work |
| 9 | Explanation provenance improvements | Medium-high | High | Medium | Low-medium | Yes | Good after primary path is clear |
| 10 | Docs/runbook tightening | Medium | High | Low | Low | Yes | Must accompany the rest |

### 6.1 Canonical operator brief

**Assessment:** Highest ROI.

Why:

- the system already produces good raw material
- operators currently have to synthesize across multiple JSON outputs
- one brief could present the product’s value in a more compelling way immediately

Recommended next artifact:

- `operator_brief.json`
- optionally `operator_brief.md` for direct human reading

This should become the single best human-facing output.

### 6.2 Minimal packet mode

**Assessment:** Extremely high ROI.

Why:

- current packet authoring is one of the main sources of friction
- many real operators need only the smallest correct contract to start
- a minimal mode would dramatically lower adoption cost without weakening the architecture

This should be additive and compile into the full stable SimulationPacket shape internally.

### 6.3 Guided packet/template flow

**Assessment:** Extremely high ROI.

Why:

- a minimal mode alone is not enough if users still do not know what to fill in
- a guided template can shape better inputs and better outputs at once

This likely belongs in:

- examples
- docs
- perhaps one very small packet-init helper

### 6.4 Output simplification / default artifact collapse

**Assessment:** High ROI, but must be done carefully.

Why:

- the run path currently produces too many equal-status artifacts
- the fix is not to delete outputs immediately
- the fix is to demote most outputs from the default operator story

Recommended approach:

- keep current stable artifacts intact for compatibility
- introduce one primary brief
- define one primary machine bundle
- demote the rest to drilldown/support artifacts
- only later consider a new `--minimal-outputs` or `--full-artifacts` mode if the compatibility tradeoff is worth it

### 6.5 Canonical agent contract

**Assessment:** High ROI for internal and downstream agent usage.

Why:

- agents need a stable, opinionated contract
- the repo already has the right structure
- it mainly lacks explicit documentation and one small machine-facing summary contract

### 6.6 Canonical agent workflow

**Assessment:** High ROI.

Why:

- the current workflow is inferable but not explicit
- a clean agent workflow will reduce misuse and drift
- it will also make AGENTS guidance more concrete

### 6.7 Real-world calibration pilot

**Assessment:** High ROI, especially for proving value.

Why:

- the repo is functionally complete
- the biggest unanswered question is now usefulness in real decision workflows
- a pilot will reveal whether the right next work is UX polish, template improvements, provenance, or tighter calibration criteria

### 6.8 Mission Control bundle simplification

**Assessment:** Worth doing, but after the primary brief and canonical paths are defined.

Why:

- Mission Control should consume a smaller, more intentional summary layer
- bundle/history/comparison/review outputs are already sufficient in capability
- the next gain is simplification, not more artifact families

### 6.9 Explanation provenance improvements

**Assessment:** Good, but secondary to primary-path clarity.

Why:

- provenance would make outputs better for both humans and agents
- but it matters more once the default path is simpler and more widely used

### 6.10 Docs/runbook tightening

**Assessment:** Required, but as a support layer to the primary changes above.

Why:

- docs alone will not solve product usability
- but docs must be rewritten once the primary operator and agent surfaces are clarified

## 7. Lowest-ROI / defer list

These should explicitly **not** be the next phase.

### 7.1 More actor-society sophistication

**Defer.**

Reason:

- bounded actor/relationship/society behavior is already implemented
- current weakness is not missing world richness
- more sophistication now would increase model complexity faster than operator value

### 7.2 More world runtime richness

**Defer.**

Reason:

- `world_runtime` already exists as an adjacent bounded system
- the core product’s next problem is not lack of runtime fidelity
- expanding this now would weaken focus

### 7.3 More adjacent-system complexity

**Defer.**

Reason:

- `execution_integration`, `learning_pipeline`, and `world_runtime` are present and sufficient for the current boundary
- more adjacent-system growth now would compete with core productization work

### 7.4 More artifact variants

**Defer.**

Reason:

- the repo already has many artifacts
- the next phase should reduce cognitive load, not multiply outputs

### 7.5 More CLI expansion

**Defer by default.**

Reason:

- the repo already exposes many commands
- only add new commands if they simplify the dominant path materially
- prefer improving defaults, templates, and docs before adding more verbs

### 7.6 More simulation sophistication without usability gains

**Explicitly defer.**

Reason:

- repo truth does not support this as the next best move
- it risks violating the product truth that this system exists to improve decision clarity before commitment

## 8. Canonical operator path

### 8.1 Current best operator path

Today, the best available operator path is:

1. create or edit a packet
2. run simulation
3. read:
   - `decision_summary.json`
   - `risk_review.json`
   - `mission_control_bundle.json`
4. later update calibration
5. later read `calibration_follow_up.json`

This works, but it is not yet the best product experience.

### 8.2 Recommended next-phase operator path

The single best operator experience should become:

1. create a **minimal packet**
2. run simulation
3. read **one primary operator brief**
4. optionally open the Mission Control bundle or risk drilldown
5. later update calibration and read one calibration follow-up brief

### 8.3 Primary command(s) that should become center-stage

Recommended primary commands:

1. packet init/template command
   - likely something like `python -m simulation_layer init-packet --mode minimal --output packet.json`
   - but only add `init-packet` if a documented minimal template flow clearly proves insufficient
   - the default posture should be: prefer template/documentation first, new verb second

2. run command
   - `python -m simulation_layer run --input packet.json --output-dir out --with-calibration`

Optional later commands remain secondary:

- `update-calibration`
- `report-calibration`
- `compare-bundles`
- `build-bundle-history`
- `review-decision-change`

### 8.4 Primary human-facing artifact

Recommended primary artifact:

- `operator_brief.json`
- `operator_brief.md` as a rendered convenience view only

`operator_brief.json` should be the canonical summary source of truth.
`operator_brief.md` should be generated from the same underlying summary object, not assembled separately.

This should become the artifact the README and runbook tell operators to open first.

### 8.5 Secondary artifacts that should remain available but not center-stage

These should remain, but move into a “drilldown/support” role:

- `decision_summary.json`
- `risk_review.json`
- `compact_report.json`
- `verbose_report.json`
- `simulation_result.json`
- `mission_control_bundle.json`
- `run_lineage_index.json`

### 8.6 What the primary brief must contain

The primary operator brief should contain, at minimum:

- decision question
- recommended path
- one-sentence why it wins
- confidence label and confidence caveat
- top 3 decision-driving assumptions
- top 3 watchpoints / risks
- what missing information could change the answer
- recommended next real-world validation step
- what would most likely reverse or weaken the recommendation
- references to deeper drilldown artifacts

This should be concise, operator-readable, and usable without opening multiple JSON files.

## 9. Canonical agent path

### 9.1 Recommended agent workflow

The best AI-agent workflow should become:

1. author or refine a packet from a minimal template
2. run simulation through the stable CLI
3. read one primary machine-facing decision contract
4. optionally read `mission_control_bundle.json` for full context
5. after outcomes exist, update calibration
6. read `calibration_report.json` or a smaller calibration contract
7. for repeated runs, read `decision_change_review.json`

### 9.2 Files that matter most to agents

For repo-level understanding:

- [AGENTS.md](/C:/Users/User/projects/simulation/AGENTS.md)
- [README.md](/C:/Users/User/projects/simulation/README.md)
- [docs/architecture/SIMULATION_LAYER_PRODUCT_BOUNDARY.md](/C:/Users/User/projects/simulation/docs/architecture/SIMULATION_LAYER_PRODUCT_BOUNDARY.md)
- [docs/runbooks/OPERATOR_RUNBOOK.md](/C:/Users/User/projects/simulation/docs/runbooks/OPERATOR_RUNBOOK.md)

For runtime usage:

- [simulation_layer/cli.py](/C:/Users/User/projects/simulation/simulation_layer/cli.py)
- [simulation_layer/contracts](/C:/Users/User/projects/simulation/simulation_layer/contracts)
- [simulation_layer/modeling/scenario_builder.py](/C:/Users/User/projects/simulation/simulation_layer/modeling/scenario_builder.py)
- [simulation_layer/scoring/engine.py](/C:/Users/User/projects/simulation/simulation_layer/scoring/engine.py)
- [simulation_layer/outputs/reports.py](/C:/Users/User/projects/simulation/simulation_layer/outputs/reports.py)
- [simulation_layer/outputs/mission_control_bundle.py](/C:/Users/User/projects/simulation/simulation_layer/outputs/mission_control_bundle.py)
- [simulation_layer/calibration/analysis.py](/C:/Users/User/projects/simulation/simulation_layer/calibration/analysis.py)
- [simulation_layer/io/serde.py](/C:/Users/User/projects/simulation/simulation_layer/io/serde.py)

### 9.3 Commands that matter most to agents

Primary:

- `python -m simulation_layer run --input packet.json --output-dir out --with-calibration`

Secondary:

- `python -m simulation_layer update-calibration ...`
- `python -m simulation_layer report-calibration ...`
- `python -m simulation_layer compare-bundles ...`
- `python -m simulation_layer review-decision-change ...`

### 9.4 Stable artifacts agents should rely on

Primary stable artifacts:

- `mission_control_bundle.json`
- `decision_summary.json`
- `decision_change_review.json`
- `calibration_report.json`
- `calibration_follow_up.json`

Recommended next-phase primary machine contract:

- `agent_decision_contract.json`

This should be the canonical machine-facing decision contract.

It should be a smaller machine-readable summary containing:

- simulation id
- decision question
- recommended path
- confidence
- key reasons
- key blockers / watchpoints
- top assumptions
- missing information
- recommended next validation step
- stable references to the full bundle and reports

### 9.5 Canonical imports/modules for agents extending the repo

Agents working on code should prefer **canonical subpackages**, not historical flat import habits:

- `simulation_layer.contracts`
- `simulation_layer.modeling.*`
- `simulation_layer.scoring.*`
- `simulation_layer.outputs.*`
- `simulation_layer.io.*`
- `simulation_layer.examples.*`
- `simulation_layer.calibration.*`

### 9.6 What agents should not touch by default

Agents should not default to changing:

- scoring heuristics/config just to solve a UX problem
- adjacent packages when the issue is operator usability in the core layer
- reference repos under [references](/C:/Users/User/projects/simulation/references)
- schemas/goldens unless the underlying contract truly changes
- Mission Control-oriented drilldown outputs when the real issue is lack of a primary brief

## 10. Major simplifications that would help most

### Simplification 1: introduce one primary brief and demote the rest

This is the single biggest simplification.

Recommended effect:

- keep current stable artifacts
- introduce `operator_brief`
- make README/runbook say “open this first”
- reposition current JSON outputs as drilldowns and machine bundle material

This improves usability without requiring architectural churn.

### Simplification 2: introduce a minimal packet path

This is the second biggest simplification.

Recommended effect:

- provide a minimal packet template/init flow
- let users supply only:
  - decision question
  - 2–4 candidate scenarios
  - explicit assumptions
  - minimal copied-state summary
- expand into the full packet structure internally

This preserves the stable architecture while dramatically reducing input friction.

### Optional later simplification: default artifact collapse

This should be considered only after the brief and minimal packet path exist.

Recommended posture:

- initially additive only
- later optionally introduce a smaller default emission mode or a clearer “full artifacts” switch

## 11. Real-use calibration pilot plan

### 11.1 Purpose

The next phase should prove whether the finished bounded system is useful in real decision workflows, not just internally coherent.

### 11.2 Pilot scope

Recommended pilot:

- 8 to 12 real decisions
- over 4 to 8 weeks
- in one narrow decision domain

Best pilot decision types:

- which path to test next
- which narrow offer to validate next
- which workflow/prototype slice to test next
- which assumption deserves the next evidence loop

Avoid mixing too many decision classes in the first pilot.

### 11.3 Packet authoring process

For each decision:

1. author a minimal packet
2. keep scenario count to 2–4
3. keep high-sensitivity assumptions explicit and limited
4. run simulation before real commitment
5. preserve the operator brief and bundle

### 11.4 Outcome recording process

For each decision:

1. record which path was actually chosen
2. record whether the recommended validation step was followed
3. record realized evidence strength and realized score
4. record whether the favored scenario was observed, partial, or invalidated
5. where relevant, record actor-response signals explicitly

### 11.5 Review cadence

Recommended review cadence:

- weekly quick review of new runs
- biweekly calibration review using:
  - `calibration_report.json`
  - `calibration_follow_up.json`
- end-of-pilot retrospective using:
  - `calibration_history_view.json`
  - `decision_change_review.json`

### 11.6 Proof criteria for usefulness

The pilot should count as success if most of these are true:

- at least 80% of planned decisions receive completed packets and outcome records
- median packet authoring time drops materially after the first few runs
- operators say the system improved clarity in at least 60-70% of pilot decisions
- the recommended next validation step is actually used in a meaningful share of runs
- the outputs reveal recurring miss patterns that lead to clear follow-up adjustments
- the system produces a better decision conversation, not just more artifacts

The pilot should **not** use “perfect predictive accuracy” as the only success criterion. The system’s purpose is disciplined decision support, not omniscience.

## 12. Mission Control consumption plan

### 12.1 What should remain primary for Mission Control

Mission Control should continue to treat these as the core artifacts:

- `mission_control_bundle.json`
- `mission_control_history_view.json`
- `mission_control_bundle_comparison.json`
- `decision_change_review.json`

These are already sufficient in capability.

### 12.2 What should improve for Mission Control

Mission Control consumption should get:

- a clearer top-level summary object inside the bundle
- less need to inspect nested raw report sections immediately
- a single operator-facing brief that can also be embedded in the bundle

Recommended bundle improvement:

- add a `primary_brief` or equivalent top section
- keep current drilldown sections intact
- avoid multiplying more peer-status Mission Control artifacts

Rule:

- the `primary_brief` inside `mission_control_bundle.json` should be derived from the same underlying summary object as `operator_brief.json`
- do not assemble a second independent summary path for Mission Control consumption

### 12.3 What can be simplified

Mission Control should consume:

- one single-run primary brief
- one multi-run comparison/review layer
- one history layer

It should not need to treat every report variant as a first-class surface.

### 12.4 What should remain outside Mission Control

These should remain outside or secondary to Mission Control:

- raw verbose scenario traces
- full raw simulation result details
- schema/golden workflows
- adjacent package run-state internals
- learning/execution/world-runtime internals unless explicitly surfaced as reviewed external systems

## 13. Docs/runbook plan

### 13.1 Rewrite README first

README should become more opinionated and shorter at the top:

- what the system is
- one primary operator path
- one primary agent path
- primary output artifact
- drilldowns and adjacent systems later

### 13.2 Tighten AGENTS.md

AGENTS should add next-phase clarity for agents:

- canonical module/import guidance
- primary artifact guidance
- what not to touch when solving UX/productization problems

### 13.3 Rewrite operator runbook around one path

The runbook should move from “minimum correct flow” to:

- start here
- minimal packet
- run
- open operator brief
- optional deeper drilldowns
- calibration loop

### 13.4 Add a dedicated agent contract doc

Recommended new doc:

- `docs/architecture/AGENT_CONTRACT.md`

It should define:

- canonical commands
- canonical artifacts
- canonical imports
- stable contract assumptions
- no-go zones

### 13.5 Add a start-here doc

Recommended new doc:

- `START_HERE.md` at repo root or a clearly linked equivalent

It should be the fastest way for a human or agent to begin correctly.

### 13.6 Add packet authoring guide / examples index

Recommended docs:

- packet creation guide
- examples index

These should explain:

- minimal packet path
- richer packet path
- when to include role/environment/external-actor data

## 14. Recommended next implementation sequence

### Phase A: Clarify the default product path

1. Design and add a primary `operator_brief`
2. Update README and runbook to make it the main human-facing output
3. Keep all existing stable artifacts intact

Success criteria:

- one standard `run` produces a usable `operator_brief.json`
- an optional `operator_brief.md` can be rendered from the same underlying summary object
- README and runbook clearly say to open the brief first
- no stable artifact is removed or silently redefined

### Phase B: Reduce input friction

4. Add minimal packet mode
5. Add guided packet/template flow
6. Add packet authoring guide and examples index

Success criteria:

- a user can author a minimal packet without editing the rich example packet directly
- the minimal path still compiles cleanly into the stable full packet contract
- docs make clear when to use minimal vs rich packet authoring
- no extra CLI command is added unless the documented template flow proves insufficient

### Phase C: Clarify the agent path

7. Add `AGENT_CONTRACT.md`
8. Define a canonical machine-facing decision contract
9. Update AGENTS with canonical module and artifact guidance

Success criteria:

- an agent can follow one documented workflow without reverse-engineering the repo
- `agent_decision_contract.json` is explicitly defined as the canonical machine-facing output
- AGENTS and the agent contract doc align on canonical commands, artifacts, and imports
- agents no longer need to infer the preferred path from multiple docs and tests

### Phase D: Simplify Mission Control consumption

10. Add a top-level brief/summary section into the Mission Control bundle
11. Demote non-primary outputs in docs and default stories
12. Keep bundle/history/comparison/review as the stable Mission Control surface

Success criteria:

- `mission_control_bundle.json` exposes one obvious top-level brief surface
- that brief is derived from the same underlying summary object as `operator_brief.json`
- Mission Control-facing docs treat bundle/history/comparison/review as the primary control-layer surface
- no new peer-status Mission Control artifact family is introduced

### Phase E: Validate usefulness in practice

13. Run a narrow real-use calibration pilot
14. Review calibration history and decision-change outputs
15. Use pilot findings to decide whether the next iteration should focus on:
    - better packet guidance
    - better brief design
    - stronger provenance
    - tighter calibration interpretation

Success criteria:

- the pilot produces enough completed runs and recorded outcomes to identify the real next bottleneck
- the team can say whether the dominant limiting factor is packet authoring, brief clarity, provenance, or calibration interpretation
- the next implementation phase is selected from pilot evidence rather than intuition alone

## 15. Stop-lines and architectural protections

The next phase must explicitly protect these boundaries.

### 15.1 No autonomy widening

Do not:

- add live execution
- add hidden orchestration
- add automatic real-world handoff from the core Simulation Layer

### 15.2 No Directive Kernel mutation

Do not:

- let packets, outputs, or adjacent-system hooks mutate kernel truth

### 15.3 No merging adjacent systems into the core

Do not:

- pull `execution_integration`, `learning_pipeline`, or `world_runtime` into `simulation_layer`

### 15.4 No Mission Control brain creep

Do not:

- turn Mission Control consumption artifacts into a second decision engine
- overload Mission Control with raw internal detail by default

### 15.5 No simulation-complexity drift as the default next step

Do not:

- prioritize more actor-society richness
- prioritize more world runtime richness
- prioritize more model sophistication

unless a real-world pilot demonstrates that usability is no longer the limiting factor.

### 15.6 No breaking stable artifacts casually

Because the repo now has a stable bounded finish line, the next phase should prefer:

- additive outputs
- additive templates
- additive docs
- explicit compatibility-preserving transitions

Only introduce breaking output simplification after the new primary path is proven better and clearly documented.
