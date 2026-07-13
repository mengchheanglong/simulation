# Improvement Plan

## Premise

The Simulation Layer is engineering-complete for its bounded scope but adoption-incomplete. The five non-negotiable rules are correct and locked in code. The contracts, scoring engine, and adjacent systems are well-built. The next phase is not more engine work. It is reducing friction, proving usefulness through real decisions, and tightening the headline framing.

The single biggest predictor of whether this becomes a tool people actually use is whether someone can get a useful answer from a real decision in under 5 minutes, then come back 30 days later to record what actually happened. Everything else is secondary.

This plan optimizes for adoption first. Engine depth, credibility work, and polish are sequenced behind adoption pressure so we are improving the parts that real use exposes, not the parts we imagine matter.

## What "good" looks like at the end

- A first-time user can describe a real decision in 5 minutes, get a usable brief, and come back later to record the outcome without re-learning the system.
- An AI coding agent can produce a valid `SimulationPacket` from a five-argument Python call without assembling nested dataclasses.
- 8-12 real decisions have been run end-to-end with calibration recorded, so the question "is the engine even directionally correct" has a concrete answer.
- The headline framing is honest about what the engine does (structured decision-making with calibration) rather than implying it predicts the future.
- The artifact surface is small enough that a new user can hold it in their head.

## Non-goals for this plan

- More simulation depth. No new models. No richer actor-society behavior. No new modeling subpackages.
- New adjacent systems. `world_runtime`, `execution_integration`, `learning_pipeline` are paused for adoption work.
- Multi-user, auth, SaaS, cloud deployment.
- Replacing the calibration loop with anything fancier than what already exists.

## Phase 1 — Friction reduction (weeks 1-3)

The goal of this phase is to make the act of using the tool feel obvious. Nothing here adds engine capability. Everything here removes a reason a real person would bounce.

### 1.1 Five-question packet builder

Add a single high-level entry point that builds a valid `SimulationPacket` from the smallest possible input:

```python
from simulation_layer.examples.builders import simulate_decision

result = simulate_decision(
    decision_question="Which validation experiment should I run next?",
    time_horizon="30d",
    candidates=[
        {"name": "Service Probe", "hypothesis": "...", "core_assumption": "..."},
        {"name": "Tool Probe",    "hypothesis": "...", "core_assumption": "..."},
    ],
    success_criteria=["one credible demand signal"],
    constraints=["solo founder, $3k budget"],
)
```

This wraps `build_simulation_packet_from_candidates`, fills in defaults for `kernel_snapshot`, `scoring_framework`, `run_metadata`, and `lineage`, runs the engine, and returns a small typed object with the brief, the recommended next step, and a `to_run_dir(path)` method.

The same shape is exposed as a CLI subcommand:

```
python -m simulation_layer ask "decision question" --candidates path-a:assumption path-b:assumption
```

Acceptance:
- A user can produce a valid run from a Python REPL in under a minute without reading any docs.
- The CLI ask command produces the same artifacts as the canonical `run` flow.
- An AI agent can produce a valid `SimulationPacket` from one function call.

### 1.2 Agent-first packet authoring

Keep the default authoring path CLI/Python-first instead of UI-first:

1. What's the decision?
2. What does winning look like (one sentence)?
3. What are 2-4 candidate paths? (free-form names)
4. For each path, what's the one assumption you're betting on, and how confident are you?
5. What's your time horizon?

Expose this through `simulate_decision(...)` and `python -m simulation_layer ask ...`. Do not rebuild a frontend unless real usage proves the CLI/Python path is blocking adoption.

Acceptance:
- The CLI/Python path produces a packet that round-trips through schema validation.
- The path writes `agent_decision_contract.json` and `operator_brief.md` without requiring UI setup.
- Existing CP-5 property test passes against the generated output.

### 1.3 Named scoring frameworks

Add 4 prebuilt named frameworks under `simulation_layer/examples/frameworks.py`, each tuned for a decision class:

- `lean_validation` — heavier weights on time-to-signal and learning-value, lower operator-load
- `enterprise_rollout` — higher weights on reversibility and risk-exposure
- `research_priority` — heavy on learning-value and progress, low on operator-load
- `hire_decision` — heavier on risk-exposure and reversibility, with a custom criterion for "team-fit-confidence"

The wizard and the `simulate_decision` helper take a `framework="lean_validation"` argument. The default is `lean_validation`. Users can still author their own framework or override weights.

Acceptance:
- Each named framework has a golden fixture and a passing schema validation test.
- Wizard and helper both accept the framework name.
- Docs reference the framework names in the operator runbook.

### 1.4 README rewrite to honest framing

The README currently leans on "shadow decision system" framing that overpromises. Rewrite the top of the README to lead with what the system actually does:

> A structured decision journal with a calibration loop. You write down 2-4 candidate paths, your assumptions and confidence, and what winning looks like. The system ranks the paths under your declared scoring framework, surfaces which assumptions are driving the answer, and recommends the single experiment most likely to change your mind. Later, you record what actually happened so you can see how well your reasoning held up.

Keep the architectural language ("Simulation Layer beside Directive Kernel") in the architecture docs. Remove it from the user-facing README. Remove the "shadow decision system" phrase from any user-facing surface.

Acceptance:
- README opens with a problem statement and a 5-minute path, not architecture.
- The phrase "shadow decision system" appears only in `Simulation_Layer_Full_Vision.md` and architecture docs.
- A first-time reader can answer "what is this for and when would I use it" from the README's first 200 words.

### 1.5 Phase 1 exit gate

Before moving to Phase 2, confirm:

- A first-time user (not the author) can produce a brief from a real decision in under 5 minutes, with no help.
- An AI coding agent can produce a valid packet from one Python call.
- All existing tests still pass. No engine logic changed.

## Phase 2 — Calibration pilot (weeks 3-7)

The goal of this phase is to get the calibration loop exercised on real decisions. Until this happens, the question "does the engine produce useful answers" has no concrete answer.

### 2.1 Pilot scope

Run 8-12 real decisions through the system over 4-8 weeks. The decisions should share a domain (recommended: "next validation experiment for the Transcendiverse roadmap") so calibration patterns are comparable across runs.

For each decision:
- Author the packet (using the new five-question builder).
- Run the simulation.
- Read the brief.
- Decide what to do (the system informs, doesn't decide).
- After 30-60 days, record what actually happened via the existing observed-outcomes flow.

### 2.2 Pilot scorecard

`docs/runbooks/CALIBRATION_PILOT_RUNBOOK.md` and `calibration_pilot_scorecard.json` already exist. Use them. Track:

- Median packet authoring time (target: under 10 minutes after run 3)
- Did the operator follow the recommended validation step? (yes/partial/no)
- Did the favored scenario win in reality? (observed/partial/invalidated)
- Did the brief change the decision the operator was about to make? (yes/no)
- Recurring miss patterns (e.g. "operator-load consistently underweighted")

### 2.3 Pilot review cadence

- Weekly: skim new runs, fix obvious authoring friction.
- Biweekly: read `calibration_report.json` and `calibration_follow_up.json` for runs that have outcome data, surface miss patterns.
- End of pilot: write `CALIBRATION_PILOT_REPORT.md` summarizing what worked, what broke, and what changed in the engine vs the UX vs the framing.

### 2.4 What success means

The pilot is successful if at least 60% of decisions get recorded outcomes, the median packet authoring time drops below 10 minutes after the third run, and the operator can name at least two recurring miss patterns. None of those criteria require the engine to be predictive — they require the loop to function.

If the pilot reveals that the scoring math is systematically off in some direction, that becomes a Phase 4 input. Don't fix the engine mid-pilot. The pilot's job is to surface what to fix.

## Phase 3 — Surface collapse and polish (weeks 7-9)

By this point the pilot has surfaced which artifacts matter and which are vestigial. This phase trims the surface based on real evidence, not guesses.

### 3.1 Default artifact reduction

Today a single run with calibration produces 12+ files. Most users only ever read `operator_brief.md`. Restructure the default `run` output to two artifacts:

- `simulation_run.json` — full machine-readable source of truth (everything currently in `simulation_result.json`, `mission_control_bundle.json`, the various reports, and the lineage index, merged into a single bundle with stable subsections).
- `operator_brief.md` — human-readable rendering.

The existing per-artifact files become *views* available on demand:

```
python -m simulation_layer extract --run simulation_run.json --view decision_summary > decision_summary.json
```

Old artifacts continue to exist as compatibility shims for the adjacent systems. The default operator path stops emitting them.

Acceptance:
- Default `run` writes 2 files.
- All existing tests still pass (compatibility shims preserve the contracts).
- Agent/CLI readers use the new bundle as their single machine-readable source.

### 3.2 Schema_version consolidation

Today there are 14+ schema_version literals. Most of them version views over the same underlying data. Collapse to 4 stable contracts:

- `sim.v1.packet.1` (renames `sim.v0.packet.1`)
- `sim.v1.run.1` (the new merged bundle)
- `sim.v1.calibration.1` (records + report + follow-up merged)
- `sim.v1.observed_outcome.1` (unchanged)

View-level schemas (`compact_report`, `decision_summary`, `risk_review`, `operator_brief`, etc.) become *projections* over `sim.v1.run.1`. They keep their JSON shape for backward compatibility but stop being independently versioned.

Acceptance:
- New code emits the 4 stable contracts.
- Old code keeps reading the view-level files via the compatibility shim.
- A migration note in the architecture docs explains the consolidation.

### 3.3 Typed agent API

Add a small public module `simulation_layer.agent` that exposes the agent path as typed Python:

```python
from simulation_layer.agent import (
    simulate,           # one-call run from minimal inputs
    summarize,          # brief -> 5-line operator summary string
    diff,               # two run IDs -> structured change review
    record_outcome,     # one-call calibration update
    open_run,           # load a run dir into a typed object
)
```

Each function is a thin wrapper over existing CLI/code paths but returns dataclass-typed results. The point is to make the agent path obvious and discoverable, not to invent new logic.

Update `AGENTS.md` to point at `simulation_layer.agent` as the canonical agent surface, alongside the existing CLI path.

Acceptance:
- An agent can complete the full canonical flow (author packet, run, read brief, record outcome, diff against prior run) using only `simulation_layer.agent`.
- Each function has a docstring with one usage example.
- Existing CLI flows continue to work unchanged.

### 3.4 Honest uncertainty in agent/operator outputs

Drop decimal precision on headline confidence in default summaries. Replace `low (0.5568)` with `low confidence`; keep decimals available in JSON drilldowns for tools that need them, but don't imply false precision in the first-read brief.

Acceptance:
- Brief headline shows tier label only by default.
- Confidence band/tier wording becomes the default; numeric value is secondary.
- Property test CP-2 still passes.

## Phase 4 — Engine credibility (weeks 9-13, gated by Phase 2 results)

This phase is conditional on what the calibration pilot reveals. Two of the three items below are baked in regardless. The third becomes a priority only if the pilot shows the engine is systematically off in a fixable way.

### 4.1 Sensitivity analysis (always do this)

Add a re-evaluation API that lets users override one or more assumption confidences and see the new ranking:

```python
result = simulate(packet)
shifted = result.with_overrides({"outbound_a1.confidence": 0.3})
print(shifted.ranking)
```

The agent/Python API exposes this through `with_overrides(...)`. This is the highest-leverage *engine* feature for both human and agent use because it converts the engine from a one-shot oracle into a sandbox you can poke at.

Acceptance:
- `with_overrides` is deterministic, fast (under 100ms), and produces a fully validated result packet.
- CLI/Python callers can preview ranking changes without a UI dependency.
- A new property test asserts that overriding a non-decision-driving assumption doesn't change the ranking, and overriding a decision-driving assumption to its opposite does.

Backend status:
- Implemented for Python callers via `FiveQuestionResult.with_overrides(...)`.
- Implemented for direct packet callers via `packet_with_assumption_confidence_overrides(...)` and `evaluate_with_assumption_confidence_overrides(...)`.
- UI wiring is intentionally out of scope unless real usage proves a UI is necessary.

### 4.2 Counterfactual replay completion (always do this)

`counterfactual_replay_corpus.json` is half-built. Finish it:

After a real outcome is recorded for the chosen scenario, the system re-scores the *non-chosen* scenarios against the same observed conditions and reports whether the favored scenario was the right call in hindsight.

This is the loop that turns calibration from "did our prediction match" into "would another path have been better." It's the single most credible signal we can produce for whether the engine is worth trusting.

Acceptance:
- After recording an outcome, `counterfactual_replay.json` is populated automatically.
- Operator/agent reports show the counterfactual alongside prediction-vs-reality.
- Documentation explains the limitations (we're re-scoring under heuristics, not running parallel realities).

### 4.3 Scoring framework refinement (only if pilot demands it)

If the calibration pilot reveals that one or more of the six default criteria is systematically miscalibrated (e.g. operator-load is always underweighted), revise the default weights and document why. Otherwise leave it alone.

The temptation will be to add more criteria or tune the math more. Resist. Refinement should be data-driven, not aesthetic. If the pilot doesn't demand it, skip this work entirely.

## Phase 5 — Agent path completion (weeks 13-15)

This phase makes the system fully fluent for AI coding agents, building on the typed API from Phase 3.

### 5.1 Conversational packet refinement

Add a `simulation_layer.agent.refine` function that takes a packet and a free-form refinement string ("the time horizon should be 60 days, not 30") and returns an updated packet. This is the iteration primitive — agents and humans don't author packets in one shot; they edit them.

Implementation note: this doesn't need an LLM internally. It can be a structured-edit interface where the agent or user provides field-level patches. The point is to expose iteration as a first-class operation, not to build a chat interface.

### 5.2 Agent decision contract simplification

The current `agent_decision_contract.json` is comprehensive but nested. Add a one-paragraph plain-English summary at the top:

```json
{
  "summary": "Founder-led Outbound is the recommended path. Confidence is low because the cold-email reply rate assumption (0.55) carries the decision. Run a narrow buyer-conversation test before committing.",
  ...existing fields...
}
```

The summary is generated deterministically from the existing fields. Agents can paste it directly into a chat without parsing JSON.

### 5.3 Run history as a queryable corpus

Expose `simulation_layer.agent.search` that lets an agent query past runs by decision question, by recommended path, or by outcome status. This is the substrate for an agent that learns from its own past decisions.

Acceptance:
- `search(question_contains="GTM")` returns a typed list of matching runs.
- `search(outcome_status="invalidated")` returns runs where reality contradicted the favored scenario.
- The CLI/agent API can use the same search primitive.

## What we're explicitly not doing

To stay disciplined, the following are out of scope for this plan:

- **No new modeling subpackages.** The current models are good enough; adoption pressure should drive any new modeling work, not the other way around.
- **No multi-user, auth, or cloud.** Local-first stays.
- **No chat or LLM integration.** The system is a thinking jig; LLMs can call it, not be embedded in it.
- **No more adjacent systems.** `world_runtime`, `execution_integration`, `learning_pipeline` are paused. They get refreshed only after the core has 50+ real decisions through it.
- **No "predict the future" framing.** Even if we get great calibration, we don't lean on language that implies predictive accuracy. We lean on language about better-structured thinking.
- **No UI polish work.** The standalone frontend has been removed; usefulness should come from the CLI, Python API, and artifacts first.

## Sequencing rationale

Phase 1 (friction reduction) before Phase 2 (calibration pilot) because the pilot only happens if authoring is fast.

Phase 2 (pilot) before Phase 3 (surface collapse) because we don't know which artifacts to keep until real users have shown us which ones they actually open.

Phase 3 (polish) before Phase 4 (credibility features) because sensitivity analysis and counterfactual replay are most valuable on top of a clean surface, and because the pilot will tell us whether the math even needs refinement.

Phase 5 (agent completion) is last because the typed API in Phase 3 is enough to be useful, and the polish in Phase 5 is best done with knowledge of how agents actually use the system in practice.

## Risks and how to handle them

**The pilot doesn't run.** Most likely failure mode. Operators don't bring real decisions, or they don't come back to record outcomes. Mitigation: pick the operator deliberately, commit to specific decisions in advance, and treat outcome recording as a calendared task, not a "when I get to it."

**The math turns out to be systematically wrong.** The scoring engine could be directionally correct or it could be lipstick on a heuristic pig. The pilot is how we find out. If it's wrong, that's a 3-4 week refinement project; if it's right, we ship Phase 4 as a confidence multiplier.

**Adoption stays narrow.** Even with all the friction removed, this is a tool for people who already think structurally about decisions. That's a small audience. Mitigation: don't try to broaden the audience; lean into being excellent for the people who already want this kind of tool.

**Surface collapse breaks the adjacent systems.** `world_runtime`, `execution_integration`, `learning_pipeline` consume specific artifacts. Mitigation: compatibility shims preserve every existing artifact path; the change is what the *default* run emits, not what's available.

**The honest framing makes the project feel less impressive.** The README currently sells harder than the engine warrants. The honest framing is more accurate but less viral. That's the right tradeoff. A tool that does what it says is more compelling long-term than a tool that overpromises.

## Definition of done for this plan

This plan is done when:

- A first-time user can author a packet, run it, read the brief, and record an outcome 30-60 days later, all in under 30 minutes total of their time.
- An AI coding agent can complete the full canonical flow with five lines of Python.
- Eight or more real decisions have outcomes recorded, and at least two recurring miss patterns have been named.
- The default run emits two artifacts, not twelve.
- The README opens with the problem and the five-minute path, not the architecture.
- The engine has sensitivity sliders and counterfactual replay, both honest about their limits.
