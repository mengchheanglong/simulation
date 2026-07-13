# Calibration Pilot Log

This is the working log for the first real-use calibration pilot.

The pilot is not trying to prove perfect prediction. It is testing whether the bounded Simulation Layer improves decision clarity, exposes load-bearing assumptions, produces useful validation steps, and creates outcome records that can improve future calibration.

## Pilot Setup

- Pilot ID: `pilot_transcendiverse_next_validation_2026_05`
- Decision domain: next validation experiment for the Transcendiverse roadmap
- Target decision count: `8` to `12`
- Target window: `2026-05-25` to `2026-07-20`
- Default follow-up interval: `30` days after each decision
- Primary human artifact: `operator_brief.json` and `operator_brief.md`
- Primary machine artifact: `agent_decision_contract.json`
- Boundary: copied-state only, no live execution, no Directive Kernel mutation

## Decision 001 - Next Step After Live Sensitivity Sliders

- Logged at: `2026-05-25`
- 30-day outcome check: `2026-06-24`
- Run directory: `runs/pilot_20260525_next_phase`
- Simulation ID: `sim_ask_1779723225481_02cef6`
- Decision question: Which next step should we take after shipping live sensitivity sliders?
- Packet mode: `ask` minimal five-question packet
- Candidate paths:
  - `Start calibration pilot`
  - `Build counterfactual replay`
  - `Polish slider and agent path`

### Simulation Recommendation

- Recommended path: `Polish slider and agent path`
- Confidence label: `low`
- Overall confidence: `0.4848`
- Main reason: strongest weighted advantage was `Learning Value`
- Key caveat: top two scenarios were close enough that a small evidence update could change the ranking
- Recommended validation step: test whether small slider/agent polish improves adoption before the pilot

### Sensitivity Findings

- Lowering confidence in `Polish slider and agent path` to `0.20` flipped the recommendation to `Start calibration pilot`.
- Raising confidence in `Start calibration pilot` to `0.80` flipped the recommendation to `Start calibration pilot`.
- Raising confidence in `Build counterfactual replay` to `0.80` did not change the recommendation.
- Counterfactual replay is not the current load-bearing option because it depends on observed outcomes that do not exist yet.

### Operator Decision

- Actual decision: start the calibration pilot now, while allowing only narrow slider/agent polish that directly improves pilot usability.
- Rationale: the model's favored path was low-confidence and highly sensitive to the assumption that more polish improves adoption before pilot use. The pilot itself is the fastest way to test that adoption assumption with real decisions.
- Recommendation followed: `partial`
- Reason if partial: the brief correctly identified polish/adoption as load-bearing, but the real commitment is to start collecting pilot evidence rather than continue speculative engineering.

### Outcome Tracking

- Recommended validation step used: partial
- Real-world validation step selected: start the calibration pilot, land Phase 1 agent-path polish, and close outcomes after the 30-day window.
- Observed outcome recorded: `true` (`2026-07-14`)
- Calibration report ready: `true`
- Outcome notes: recorded late (after `2026-06-24`). Artifacts: `observed_outcomes.json`, `updated_calibration_records.json`, `calibration_report.json`, `counterfactual_replay_corpus.json`.

### Observed Result (2026-07-14)

- Chosen path in reality: `Start calibration pilot` (operator overrode low-confidence polish recommendation)
- Observed statuses: pilot `partial`, polish `partial`, counterfactual `partial`
- Report readiness: `watch`
- Mean absolute score error: `0.7954`
- Counterfactual replay: **favored path changed** from `Polish slider and agent path` → `Start calibration pilot`
- Learning: the model’s favored polish path was weaker than the operator’s pilot commitment; replay agrees with the operator after outcomes.

### What To Watch

- Packet authoring volume is still the main bottleneck (2 of 8–12 target decisions).
- Outcome recording latency is a process miss; close outcomes on the check date, not weeks later.
- Counterfactual replay is now usable because outcomes exist.

## Decision 002 - Wait-Window Engineering Task

- Logged at: `2026-05-25`
- 30-day outcome check: `2026-06-24`
- Run directory: `runs/pilot_20260525_wait_window_task`
- Simulation ID: `sim_ask_1779723656535_4d9978`
- Decision question: Which wait-window task should we ship before the first pilot outcome lands?
- Packet mode: `ask` minimal five-question packet
- Candidate paths:
  - `Counterfactual replay scaffolding`
  - `Sensitivity findings persistence`
  - `Gate A first-time user test`

### Simulation Recommendation

- Recommended path: `Counterfactual replay scaffolding`
- Confidence label: `low`
- Overall confidence: `0.4848`
- Main reason: strongest weighted advantage was `Time to Signal`
- Key caveat: top two scenarios were close enough that a small evidence update could change the ranking
- Recommended validation step: test whether replay scaffolding makes the first calibration review sharper and avoids manual hindsight analysis

### Sensitivity Findings

- Lowering confidence in `Counterfactual replay scaffolding` to `0.20` flipped the recommendation to `Sensitivity findings persistence`.
- Raising confidence in `Sensitivity findings persistence` to `0.80` flipped the recommendation to `Sensitivity findings persistence`.
- Raising confidence in `Gate A first-time user test` to `0.80` flipped the recommendation to `Gate A first-time user test`.
- All three paths are assumption-sensitive; the current decision depends on which wait-window benefit is treated as most urgent.

### Operator Decision

- Actual decision: build bounded counterfactual replay scaffolding now.
- Rationale: the first pilot outcome will need structured hindsight analysis; replay scaffolding can be built without adding live execution, autonomy, or more simulation depth.
- Recommendation followed: `yes`
- Reason if partial: not applicable

### Outcome Tracking

- Recommended validation step used: yes
- Real-world validation step selected: land bounded counterfactual replay scaffolding and exercise it on Decision 001/002 outcomes.
- Observed outcome recorded: `true` (`2026-07-14`)
- Calibration report ready: `true`
- Outcome notes: recorded late (after `2026-06-24`). Artifacts: `observed_outcomes.json`, `updated_calibration_records.json`, `calibration_report.json`, `counterfactual_replay_corpus.json`.

### Observed Result (2026-07-14)

- Chosen path in reality: `Counterfactual replay scaffolding` (recommendation followed)
- Observed statuses: replay scaffolding `observed`, sensitivity persistence `partial`, Gate A `invalidated`
- Report readiness: `needs_attention` (one invalidated path + material score mismatch)
- Mean absolute score error: `1.4434`
- Counterfactual replay: **favored path unchanged** (`Counterfactual replay scaffolding` remained strongest under observed evidence)
- Learning: wait-window engineering that unblocks the first calibration review paid off; Gate A remains important but was not the right wait-window task; sensitivity backend exists but default persistence is still incomplete.

### What To Watch

- Keep replay bounded: no invented outcomes for unobserved branches.
- Prefer process fixes (more pilot decisions, on-time outcome close-out) over more engine depth.
- Gate A still needs an external first-time user; do not mark Phase 1 fully complete until then.

## Decision 003 - Next Move After First Outcome Close-Out

- Logged at: `2026-07-14`
- 30-day outcome check: `2026-08-13`
- Run directory: `runs/pilot_20260714_next_after_outcomes`
- Simulation ID: `sim_ask_1783962817254_8568d5`
- Decision question: After closing the first two pilot outcomes, what should we do next for Simulation Layer adoption?
- Packet mode: `simulate_decision` five-question packet (`lean_validation`)
- Candidate paths:
  - `Author three more pilot decisions this week`
  - `Persist sensitivity findings by default`
  - `Run Gate A first-time user test`

### Simulation Recommendation

- Recommended path: `Author three more pilot decisions this week`
- Confidence label: `low`
- Overall confidence: `0.4848`
- Main reason: strongest weighted advantage under lean validation for learning value / time-to-signal from real decisions
- Key caveat: top scenarios remain close; confidence is low
- Recommended validation step: test the assumption that pilot volume is the main missing input for useful calibration patterns

### Sensitivity Findings

- Single-assumption confidence probes at `0.20` and `0.85` did not flip the favored path.
- Ranking currently looks stable under isolated confidence edits; the decision is more constrained by pilot process volume than by one brittle assumption knob.

### Operator Decision

- Actual decision: prioritize authoring more real pilot decisions immediately; keep Gate A and sensitivity-persistence as secondary backlog items.
- Rationale: Decisions 001–002 now have closed outcomes and replay evidence. The dominant miss is sample size (2 of 8–12), not missing engine features. More real decisions will expose whether brief clarity, authoring friction, or scoring miss patterns dominate.
- Recommendation followed: `yes`
- Reason if partial: not applicable

### Outcome Tracking

- Recommended validation step used: yes (same day)
- Real-world validation step selected: author three additional real project decisions through `simulate_decision` and log them (Decisions 004–006).
- Observed outcome recorded: `false` (full 30-day outcome still open)
- Calibration report ready: `false`
- Outcome notes: interim progress recorded `2026-07-14`; final outcome on or after `2026-08-13`.

### Interim Progress (2026-07-14)

- Authored and logged Decisions 004, 005, and 006 the same day Decision 003 was opened.
- This validates that pilot volume can move when operator attention is focused; it does not yet close the 30-day outcome.

### What To Watch

- Keep the cadence: more decisions only help if outcomes are closed on time.
- Near-ties with ~0.48 confidence continue; operator judgment remains required.
- Gate A remains open and should be scheduled, but not ahead of pilot volume.

## Decision 004 - Packet Authoring Friction

- Logged at: `2026-07-14`
- 30-day outcome check: `2026-08-13`
- Run directory: `runs/pilot_20260714_packet_authoring_friction`
- Simulation ID: `sim_ask_1783963177927_0586b8`
- Decision question: How should we reduce packet authoring friction for the next five pilot decisions?
- Packet mode: `simulate_decision` (`lean_validation`)
- Candidate paths:
  - `Keep ask CLI only`
  - `Add packet templates for recurring decision classes`
  - `Add interactive prompt wizard in CLI`

### Simulation Recommendation

- Recommended path: `Add packet templates for recurring decision classes`
- Confidence label: `low`
- Overall confidence: `0.4848`
- Recommended validation step: test whether templates cut authoring time under 10 minutes

### Sensitivity Findings

- Single-assumption probes at `0.20` / `0.85` did not flip the favored path.

### Operator Decision

- Actual decision: add lightweight pilot packet templates now; do not build an interactive wizard yet.
- Rationale: templates are the smallest durable fix that reuses the existing `ask` / `simulate_decision` path. A wizard is more engineering than the pilot needs.
- Recommendation followed: `yes`
- Implemented: `docs/runbooks/PILOT_PACKET_TEMPLATES.md`

### Outcome Stub

- Evidence that will count: next three pilot decisions authored with a template reference, each under ~10 minutes wall-clock once the question is known.
- Observed outcome recorded: `false`
- Calendar reminder: set for `2026-08-13` — `SL pilot outcome: Decision 004`

## Decision 005 - Outcome Recording Process

- Logged at: `2026-07-14`
- 30-day outcome check: `2026-08-13`
- Run directory: `runs/pilot_20260714_outcome_recording_process`
- Simulation ID: `sim_ask_1783963178370_12f3ac`
- Decision question: How should we stop missing the 30-day outcome close-out?
- Packet mode: `simulate_decision` (`lean_validation`)
- Candidate paths:
  - `Calendar reminder plus pilot log checklist`
  - `CLI command that lists overdue calibration records`
  - `Require outcome stub at decision time`

### Simulation Recommendation

- Recommended path: `Calendar reminder plus pilot log checklist`
- Confidence label: `low`
- Overall confidence: `0.4848`
- Recommended validation step: test whether process discipline, not new software, fixes late outcomes

### Sensitivity Findings

- Single-assumption probes at `0.20` / `0.85` did not flip the favored path.

### Operator Decision

- Actual decision: install process controls now — outcome stub at decision time, close-out checklist in the runbook, overdue definition, calendar reminders. Defer overdue-CLI work unless process fails again.
- Rationale: both closed outcomes so far were late; that is an operating miss. Decision 005’s favored path matches the evidence.
- Recommendation followed: `yes` (and absorbs the useful part of “outcome stub at decision time”)
- Implemented: outcome checklist in `CALIBRATION_PILOT_RUNBOOK.md`; outcome stubs on new log entries

### Outcome Stub

- Evidence that will count: next closed decision recorded within 3 days of its check date.
- Observed outcome recorded: `false`
- Calendar reminder: set for `2026-08-13` — `SL pilot outcome: Decision 005`

## Decision 006 - Remaining Pilot Domain

- Logged at: `2026-07-14`
- 30-day outcome check: `2026-08-13`
- Run directory: `runs/pilot_20260714_remaining_pilot_domain`
- Simulation ID: `sim_ask_1783963178432_e0d4aa`
- Decision question: What decision domain should the remaining pilot decisions use?
- Packet mode: `simulate_decision` (`research_priority`)
- Candidate paths:
  - `Stay on Simulation Layer adoption/roadmap`
  - `Mix in personal/operator work decisions`
  - `Use one external project domain only`

### Simulation Recommendation

- Recommended path: `Use one external project domain only`
- Confidence label: `low`
- Overall confidence: `0.4848`
- Recommended validation step: test whether a non-meta domain avoids self-referential bias

### Sensitivity Findings

- Raising confidence in stay-on-roadmap or mix-in-personal **flips** the recommendation.
- Lowering confidence in external-domain-only flips back to stay-on-roadmap.
- This decision is highly assumption-sensitive; do not treat the baseline ranking as strong.

### Operator Decision

- Actual decision: **partial follow** — keep the primary pilot domain as **Simulation Layer adoption/roadmap** for Decisions 001–00N so calibration stays comparable; add **one external-domain transfer decision** after Decision 008 rather than restarting the pilot now.
- Rationale: the pilot runbook requires one domain for comparability; six decisions are already on this domain. A full switch would discard comparability. The model’s concern about self-reference is real, so schedule one external decision as a transfer check instead of a domain reset.
- Recommendation followed: `partial`

### Outcome Stub

- Evidence that will count: remaining decisions stay mostly same-domain; one external decision is logged before pilot end; operator can still name recurring miss patterns across the same-domain set.
- Observed outcome recorded: `false`
- Calendar reminder: set for `2026-08-13` — `SL pilot outcome: Decision 006`

## Pilot Scorecard Snapshot (2026-07-14, end of day)

| Metric | Current |
|---|---|
| Decisions logged | 6 |
| Decisions with observed outcomes | 2 |
| Outcome recording on-time | 0 / 2 (both closed late) |
| Recommendation followed | partial, yes, yes, yes, yes, partial |
| Counterfactual path changes | 1 / 2 closed decisions |
| Dominant bottleneck | on-time outcome close-out (volume improved today) |
| Engine depth needed now | no |
| Process fixes shipped today | packet templates, outcome checklist/stubs |

### Recurring Miss Patterns (so far)

1. **Process latency:** outcomes were not recorded at the 30-day check date.
2. **Volume shortfall:** was 3/12; now 6/12 after focused authoring — still short of 8–12.
3. **Low-confidence near-ties:** many asks return ~0.48 confidence; operator judgment remains essential.
4. **Polish vs evidence:** Decision 001 model favored polish; reality and counterfactual favored starting the pilot.
5. **Self-referential pilot risk:** too many decisions about the tool itself; schedule one external-domain transfer decision later.

## Decision 007 - Gate A Prep

- Logged at: `2026-07-14`
- 30-day outcome check: `2026-08-13`
- Run directory: `runs/pilot_20260714_gate_a_prep`
- Simulation ID: `sim_ask_1783963380570_4e40d3`
- Decision question: How should we prepare for the Gate A first-time user test?
- Packet mode: `simulate_decision` (`lean_validation`)
- Candidate paths:
  - `Give only README five-minute path`
  - `Give README plus one filled example packet`
  - `Live walkthrough with operator present`

### Simulation Recommendation

- Recommended path: `Give only README five-minute path`
- Confidence label: `low`
- Overall confidence: `0.4848`
- Recommended validation step: test whether README alone is enough for a cold user

### Sensitivity Findings

- Lowering confidence in README-only flips to README+example.
- Raising confidence in README+example or live walkthrough can flip the ranking.
- Highly sensitive; treat as protocol design, not a strong model claim.

### Operator Decision

- Actual decision: **for scored Gate A, README only** (preserves pass criteria). Separately prepare operator-only practice materials (filled example + dry-run notes) so the operator is ready without contaminating the user attempt.
- Rationale: giving the user extra materials would invalidate Gate A. Practice materials for the operator are still useful and were created under `docs/examples/`.
- Recommendation followed: `yes` for the scored protocol; practice pack is operator-side only
- Implemented: `docs/examples/GATE_A_PRACTICE.md`, `docs/examples/filled_gate_a_practice_packet/`

### Outcome Stub

- Evidence that will count: a real first-time user attempt is timed and recorded in `PHASE_1_EXIT_GATE_REPORT.md` using README only.
- Observed outcome recorded: `false`
- Calendar reminder: `2026-08-13` — `SL pilot outcome: Decision 007`
- Tracking file: `runs/pilot_20260714_gate_a_prep/pilot_tracking.json`

## Decision 008 - Overdue Tooling

- Logged at: `2026-07-14`
- 30-day outcome check: `2026-08-13`
- Run directory: `runs/pilot_20260714_overdue_tooling`
- Simulation ID: `sim_ask_1783963380653_e62c82`
- Decision question: Should we build an overdue-outcomes CLI before more pilot volume?
- Packet mode: `simulate_decision` (`lean_validation`)
- Candidate paths:
  - `Defer tooling; rely on checklist and calendar`
  - `Build overdue list CLI now`
  - `Add outcome due date field into run artifacts`

### Simulation Recommendation

- Recommended path: `Add outcome due date field into run artifacts`
- Confidence label: `low`
- Overall confidence: `0.4848`
- Recommended validation step: test whether structured due dates are the root miss

### Sensitivity Findings

- Raising confidence in defer-tooling or overdue-CLI can flip the ranking.
- Lowering confidence in due-date-field flips to defer-tooling.
- Assumption-sensitive near-tie.

### Operator Decision

- Actual decision: **partial follow** — add a lightweight `pilot_tracking.json` due-date file per open pilot run **outside** core engine schemas, plus a tiny `scripts/list_pilot_overdue.py` helper. Do **not** change core Simulation Layer contracts or block pilot volume for a bigger artifact redesign.
- Rationale: Decision 005 said process first. Decision 008’s model pick is still useful as “make due dates visible.” A pilot-only tracking file + script is enough without engine churn.
- Recommendation followed: `partial`
- Implemented: `pilot_tracking.json` on pilot runs; `scripts/list_pilot_overdue.py`

### Outcome Stub

- Evidence that will count: next outcome close-out is on time; overdue script correctly classifies open vs recorded runs.
- Observed outcome recorded: `false`
- Calendar reminder: `2026-08-13` — `SL pilot outcome: Decision 008`
- Tracking file: `runs/pilot_20260714_overdue_tooling/pilot_tracking.json`

## Decision 009 - External Transfer (personal/work focus)

- Logged at: `2026-07-14`
- 30-day outcome check: `2026-08-13`
- Run directory: `runs/pilot_20260714_external_transfer_decision`
- Simulation ID: `sim_ask_1783963380683_fabb88`
- Decision question: For a solo operator with limited weekly focus time, which personal work commitment should get the next two-week block?
- Packet mode: `simulate_decision` (`lean_validation`)
- Domain: **external / personal-work** (transfer check; not Simulation Layer feature work)
- Candidate paths:
  - `Deep work on one client/project deliverable`
  - `Job/skills portfolio update`
  - `Health and schedule reset`

### Simulation Recommendation

- Recommended path: `Health and schedule reset`
- Confidence label: `low`
- Overall confidence: `0.4848`
- Recommended validation step: test whether schedule sustainability is the load-bearing constraint

### Sensitivity Findings

- Raising confidence in deliverable-deep-work or portfolio-update can flip the ranking.
- Lowering confidence in health/schedule reset flips to deliverable deep work.
- Highly sensitive; operator context dominates.

### Operator Decision

- Actual decision: **partial follow** — install a simple two-week schedule guardrail first (max two focused sessions/day, one primary commitment), then put the primary commitment on **one external deliverable** rather than portfolio rewrite.
- Rationale: the model is right that schedule collapse kills both options. A pure “health reset” with no deliverable often becomes avoidance. Combine the schedule constraint with one shippable external deliverable.
- Recommendation followed: `partial`
- Real validation step: for the next 14 days, protect a written weekly schedule and finish one named external deliverable slice.

### Outcome Stub

- Evidence that will count: written weekly schedule exists; one external deliverable slice is shipped or blocked by a named constraint by `2026-07-28`.
- Observed outcome recorded: `false`
- Calendar reminder: `2026-08-13` — `SL pilot outcome: Decision 009` (interim check `2026-07-28`)
- Tracking file: `runs/pilot_20260714_external_transfer_decision/pilot_tracking.json`

## Pilot Scorecard Snapshot (2026-07-14, final)

| Metric | Current |
|---|---|
| Decisions logged | 9 |
| Decisions with observed outcomes | 2 |
| Outcome recording on-time | 0 / 2 (both closed late) |
| Recommendation followed | mixed: mostly yes/partial |
| Counterfactual path changes | 1 / 2 closed decisions |
| Same-domain decisions | 8 |
| External transfer decisions | 1 (009) |
| Dominant bottleneck | on-time outcome close-out |
| Engine depth needed now | no |
| Process fixes shipped | templates, checklist/stubs, pilot_tracking + overdue script, Gate A practice pack |

### Recurring Miss Patterns (so far)

1. **Process latency:** outcomes recorded late after check dates.
2. **Volume:** recovered from 3 → 9; target remains 8–12 (met minimum count, still want quality + outcomes).
3. **Low-confidence near-ties:** many asks ~0.48; operator judgment required.
4. **Polish vs evidence:** Decision 001 favored polish; reality favored pilot.
5. **Self-reference:** most decisions were about the tool; Decision 009 starts transfer testing.
6. **Assumption sensitivity:** domain/tooling/personal decisions flip easily under confidence edits.

### Open Actions

1. Set calendar reminders for the `2026-08-13` outcome cluster (003–009).
2. Run `python scripts/list_pilot_overdue.py` weekly.
3. Schedule a real Gate A volunteer using README-only protocol.
4. Execute Decision 009 validation: two-week schedule + one external deliverable slice by `2026-07-28`.
5. Do not start surface-collapse / typed agent API work until at least one more outcome is closed on time.
6. Prefer closing outcomes over authoring Decision 010+ unless a real decision is forced.
