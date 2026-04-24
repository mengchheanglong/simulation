# AGENTS.md

## Purpose
This folder is for building and studying the **Simulation Layer** for the Transcendiverse operating system.

The Simulation Layer is a **shadow-decision system**. Its job is to evaluate candidate plans, role behaviors, and environmental assumptions using **copied state** from the live system, then return structured comparisons, risk maps, and recommended real-world experiments.

It is **not** a live execution engine.
It is **not** a second Directive Kernel.
It is **not** a generic chat agent.

Read `Simulation_Layer_Full_Vision.md` first. That file is the primary vision document for this folder.

---

## Current Folder Meaning

### `Simulation_Layer_Full_Vision.md`
Primary architecture and vision source of truth for this folder.

Use it to understand:
- why the Simulation Layer exists
- what it should and should not do
- where it sits relative to Directive Kernel, Mission Control, OpenClaw, and Memory
- expected inputs, outputs, phases, and stop-lines

### `references/oasis/`
Reference material for **multi-agent interaction**, environment modeling, social simulation patterns, and large-scale scenario behavior.

Treat it as a **reference system**, not a dependency to adopt blindly.

### `references/MiroFish/`
Reference material for **simulation framing**, strategic forecasting, and scenario exploration on top of agent systems.

Treat it as a **reference system**, not a product template to clone directly.

---

## Architecture Position
The full architecture is:
- **Goal / Direction** = defines objective, constraints, and success criteria
- **Directive Kernel** = self-evolving execution + org intelligence
- **Simulation Layer** = shadow evaluation of candidate futures
- **Mission Control** = visibility, control, reporting, operator-facing dashboard
- **OpenClaw** = personal assistant
- **Memory** = assumptions, outputs, calibration, long-term knowledge

The Simulation Layer must stay **beside** Directive Kernel, not above it and not inside Mission Control.

---

## Non-Negotiable Rules

### 1. Copied-state only
The Simulation Layer may read:
- goal context
- a bounded kernel snapshot
- explicit assumptions
- prior outcome records

It must **not**:
- mutate live kernel state
- trigger live execution
- silently write back decisions as truth
- become a hidden authority

### 2. No second brain
Do not recreate:
- kernel routing logic
- host-side workflow engines
- task queues
- autonomous live orchestration

The Simulation Layer evaluates futures. It does not run the company.

### 3. Structured outputs only
Avoid vague narrative-only output.
Every simulation result should clearly include:
- assumptions
- time horizon
- confidence level
- scoring framework
- risks / fragile points
- recommended next real-world validation step

### 4. Bounded candidates first
Prefer comparing explicit candidate plans instead of exploring infinite strategy space.

Good:
- research-first vs product-first
- automation-heavy vs manual-validation-heavy
- narrow-market vs broad-market entry

Bad:
- open-ended speculative worldbuilding with no scoring discipline

### 5. Reality stays above simulation
Simulation can inform choices.
It cannot replace real experiments, operator judgment, or actual outcome tracking.

---

## What Codex Should Optimize For
When working in this folder, optimize for:
1. **clarity of decision support**
2. **clean architecture boundaries**
3. **small, testable simulation packets**
4. **explicit assumptions**
5. **calibration against reality later**
6. **Mission Control-friendly outputs**

When improving usability or productization, prefer:
- one canonical operator path
- one canonical agent path
- additive simplification over more simulation depth
- stable artifact contracts over more peer-status outputs

Do **not** optimize for:
- maximum complexity
- giant agent societies too early
- flashy demos without disciplined outputs
- hidden autonomy
- premature world-model ambition

---

## Recommended Maturity Path

### Phase 0 — Architecture and contracts
Focus on:
- simulation packet schema
- scenario schema
- scoring framework schema
- simulation result schema
- assumption tracking
- clear integration boundaries with Directive Kernel and Mission Control

### Phase 1 — Simulation v0
Build a **branch comparison engine**.

Input:
- one goal
- one bounded kernel snapshot
- 2–5 candidate plans
- explicit assumptions
- a scoring framework

Output:
- ranked scenarios
- risk map
- confidence band
- recommended next real-world experiment

This is the preferred first real implementation.

### Phase 2 — Simulation v1
Add **role interaction simulation**.

Use read-only role/org state from Directive Kernel and simulate how different role behaviors affect outcomes.

### Phase 3 — Simulation v2
Add richer environment and agent-society behavior only after v0 and v1 are stable and calibrated.

Do not start here.

---

## Reference Usage Rules

### Use `references/oasis/` for
- agent interaction ideas
- social simulation patterns
- environment/event modeling
- scaling concepts
- scenario design inspiration

### Use `references/MiroFish/` for
- strategic simulation framing
- forecasting-style outputs
- simulation workflow ideas
- report/result presentation ideas

### Do not do this
- do not copy either repo blindly
- do not inherit their assumptions unless they fit this architecture
- do not let the reference repos redefine the Simulation Layer mission
- do not turn this folder into a clone attempt

Reference repos are for **extraction of useful patterns**, not product identity.

---

## Required Working Style
Before major code changes, Codex should:
1. read `Simulation_Layer_Full_Vision.md`
2. inspect relevant files in `references/oasis/` and `references/MiroFish/`
3. state what architectural boundary the proposed change belongs to
4. explain whether the change affects:
   - contracts
   - engine logic
   - scenario generation
   - scoring
   - output/report formatting
5. prefer a short plan markdown file before large implementation work

For significant changes, create a plan file first, for example:
- `SIMULATION_LAYER_IMPLEMENTATION_PLAN.md`
- `SIMULATION_PACKET_SCHEMA_PLAN.md`
- `SIMULATION_V0_BRANCH_COMPARISON_PLAN.md`

Do not jump into large implementation without first making the intended boundary explicit.

---

## Preferred Deliverables
Good deliverables in this folder include:
- architecture docs
- simulation packet contracts
- scenario schemas
- scoring models
- evaluation logic
- calibration record structures
- small executable prototypes
- comparison/report generators
- tests for deterministic simulation behavior
- explicit agent-facing contract docs and machine-facing decision contracts

Avoid starting with:
- big frontends
- chat interfaces
- live execution integrations
- giant autonomous multi-agent environments

---

## Stop-Lines
Codex must stop and call out the issue if a proposed change would:
- write into live Directive Kernel state
- create a new execution queue
- blur the boundary between simulation and real execution
- add hidden autonomy
- replace Mission Control's rendering role
- convert this layer into a generic assistant
- skip explicit assumptions or scoring discipline
- add environment complexity without a stable v0 comparison engine

---

## Minimum Definition of “Good”
A good Simulation Layer change should make the system better at answering:
- Which path should we test next?
- Why does that path look stronger?
- What assumptions are driving that answer?
- What are the biggest risks?
- What real-world validation step should happen next?

If a change does not help answer those questions more clearly, it is probably not a priority.

---

## If You Need A First Task
If no explicit task is given, start here:

1. Audit the folder structure and summarize what is reference material vs implementation material.
2. Propose the minimum contract set for Simulation v0:
   - goal packet
   - kernel snapshot packet
   - scenario packet
   - scoring framework
   - simulation result packet
3. Write that proposal into a markdown file first.
4. Only then suggest bounded implementation steps.

---

## Final Rule
Keep the Simulation Layer honest.
It exists to improve **decision clarity before real commitment**.
If it starts acting like reality, execution, or authority, the design has drifted.

## Current Canonical Agent Path

For the current next-phase usability work, treat this as the canonical agent flow:

1. generate a minimal packet with `python -m simulation_layer write-example --output packet.json --mode minimal`
2. run simulation with `python -m simulation_layer run --input packet.json --output-dir out --with-calibration`
3. read `out/agent_decision_contract.json` first
4. use `out/mission_control_bundle.json` only for deeper drilldown
5. later update calibration and compare runs through the existing report/review artifacts

Canonical code imports for repo work should come from:

- `simulation_layer.contracts`
- `simulation_layer.modeling.*`
- `simulation_layer.scoring.*`
- `simulation_layer.outputs.*`
- `simulation_layer.io.*`
- `simulation_layer.examples.*`
- `simulation_layer.calibration.*`
