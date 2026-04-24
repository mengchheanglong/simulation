# Simulation Reference Feature Adoption Plan

Status: completed in bounded form as of 2026-04-23.

## Purpose
This document extracts the actually useful feature patterns from:

- [references/oasis](C:/Users/User/projects/simulation/references/oasis)
- [references/MiroFish](C:/Users/User/projects/simulation/references/MiroFish)

and maps them onto the current project structure in:

- [simulation_layer](C:/Users/User/projects/simulation/simulation_layer)
- [world_runtime](C:/Users/User/projects/simulation/world_runtime)
- [learning_pipeline](C:/Users/User/projects/simulation/learning_pipeline)
- [execution_integration](C:/Users/User/projects/simulation/execution_integration)

It is a planning document only. It does not imply direct code adoption or cloning.

## Boundary
This analysis stays inside:

- architecture planning
- future engine logic planning
- future scenario generation planning
- future scoring/reporting planning
- future adjacent-system planning

It does not change the project stop-lines defined in:

- [Simulation_Layer_Full_Vision.md](C:/Users/User/projects/simulation/Simulation_Layer_Full_Vision.md)
- [SIMULATION_LAYER_PRODUCT_BOUNDARY.md](C:/Users/User/projects/simulation/SIMULATION_LAYER_PRODUCT_BOUNDARY.md)
- [AGENTS.md](C:/Users/User/projects/simulation/AGENTS.md)

## Current Project State
The repo is already past the original v0-v2 vision in bounded form. It now has:

- bounded scenario comparison
- role interaction modeling
- environment modeling
- uncertainty ranges
- shadow execution with adaptive propagation
- bounded external actor and actor-society modeling
- calibration and multi-run learning history
- Mission Control-oriented artifacts
- adjacent bounded systems for execution handoff, learning proposals, and sandbox world runtime

So the question is not "what big pieces are missing?".
The question is "which reference patterns are still worth importing to improve the system without breaking its identity?".

## Reference Reading Basis
This plan is based primarily on:

### OASIS
- [references/oasis/README.md](C:/Users/User/projects/simulation/references/oasis/README.md)
- [references/oasis/docs/key_modules/environments.mdx](C:/Users/User/projects/simulation/references/oasis/docs/key_modules/environments.mdx)
- [references/oasis/docs/key_modules/social_agent.mdx](C:/Users/User/projects/simulation/references/oasis/docs/key_modules/social_agent.mdx)
- [references/oasis/docs/simulation/simulation.mdx](C:/Users/User/projects/simulation/references/oasis/docs/simulation/simulation.mdx)
- [references/oasis/oasis/environment/env.py](C:/Users/User/projects/simulation/references/oasis/oasis/environment/env.py)
- [references/oasis/oasis/social_agent/agent_graph.py](C:/Users/User/projects/simulation/references/oasis/oasis/social_agent/agent_graph.py)

### MiroFish
- [references/MiroFish/README.md](C:/Users/User/projects/simulation/references/MiroFish/README.md)
- [references/MiroFish/backend/app/services/simulation_runner.py](C:/Users/User/projects/simulation/references/MiroFish/backend/app/services/simulation_runner.py)
- [references/MiroFish/backend/app/services/report_agent.py](C:/Users/User/projects/simulation/references/MiroFish/backend/app/services/report_agent.py)
- [references/MiroFish/backend/app/services/simulation_config_generator.py](C:/Users/User/projects/simulation/references/MiroFish/backend/app/services/simulation_config_generator.py)

## High-Level Conclusion
OASIS and MiroFish are useful here in very different ways:

- OASIS is useful mainly as a source of runtime structure, interaction/event taxonomy, environment stepping, and graph-oriented actor relationships.
- MiroFish is useful mainly as a source of workflow packaging, simulation preparation, operator progress surfaces, and report-generation workflow ideas.

The correct use is selective extraction.
The wrong use would be turning this repo into:

- a social platform simulator clone of OASIS
- a product-stack clone of MiroFish

## What Is Useful From OASIS

### 1. Explicit step-based environment control
Why it is useful:
- OASIS has a clean `reset -> step -> close` environment lifecycle and explicit action injection through environment actions.
- That pattern is good for [world_runtime](C:/Users/User/projects/simulation/world_runtime), where bounded cycles already exist but are still relatively simple.

Why it fits:
- It improves inspectability of sandbox progression.
- It does not require live execution.

Where it should land:
- `world_runtime/runtime.py`
- possibly a future `world_runtime/actions.py` or `world_runtime/events.py`

Adoption level:
- useful next

### 2. Agent graph / relationship topology as copied-state structure
Why it is useful:
- OASIS treats agent relationships as a first-class graph.
- This is a strong fit for the project's bounded actor-society runtime.

Why it fits:
- The current repo already models external actors and actor-society cycles.
- A lightweight copied-state relationship graph would make those cycles more explainable and less purely aggregate.

Where it should land:
- `simulation_layer/contracts/`
- `simulation_layer/modeling/`
- `world_runtime/`

Adoption level:
- useful next

Important constraint:
- Keep it copied-state and bounded.
- Do not add a live graph database dependency just because OASIS supports Neo4j.

### 3. Explicit action taxonomy
Why it is useful:
- OASIS gives concrete action types and environment interventions.
- This helps define clearer event/interaction kinds for bounded actor-society simulation.

Why it fits:
- The repo already has interaction cycles and actor responses.
- A stronger taxonomy would improve trace clarity, calibration, and future world-runtime reporting.

Where it should land:
- `simulation_layer/contracts/`
- `world_runtime/contracts` if that package is later expanded

Adoption level:
- useful next

### 4. Time-step controls and activation windows
Why it is useful:
- OASIS uses explicit clocks, activation sets, and per-step control.
- This maps well to the repo's existing progression steps and bounded cycle limits.

Why it fits:
- It would improve the realism of bounded runtime slices without pushing into open-ended recursion.

Where it should land:
- `world_runtime/`
- possibly `simulation_layer/scoring/` if shadow traces begin using richer bounded activation timing

Adoption level:
- useful next

### 5. Counterfactual / alignment-to-reality experiment framing
Why it is useful:
- OASIS includes real-vs-sim analysis and counterfactual experiment patterns.
- That is directly aligned with this repo's calibration philosophy.

Why it fits:
- This repo already has calibration reports and learning history.
- It still lacks a stronger "counterfactual replay set" style fixture corpus.

Where it should land:
- `simulation_layer/examples/`
- `artifacts/goldens/`
- `learning_pipeline/`

Adoption level:
- useful later

### 6. Interview-style probing of simulated entities
Why it is useful:
- OASIS supports interview actions.
- MiroFish also operationalizes agent interviews.
- This pattern is valuable for explainability: "why did this actor respond this way?".

Why it fits:
- It could become a read-only introspection tool over bounded simulation outputs.

Where it should land:
- `world_runtime/`
- possibly a future report/debug path, not the core scoring path

Adoption level:
- useful later

Important constraint:
- Keep this as post-simulation explanation or sandbox probing.
- Do not let it become a generic chat layer inside Simulation Layer.

## What Is Useful From MiroFish

### 1. Clear multi-stage operator workflow
Why it is useful:
- MiroFish is explicit about stages: graph build, environment setup, simulation, report generation, interaction.
- This is valuable as a product/workflow framing pattern.

Why it fits:
- The current repo has the underlying pieces, but the operator journey across systems is still scattered.

Where it should land:
- top-level docs
- future orchestration docs
- possibly a thin non-executing workflow manifest layer across packages

Adoption level:
- useful next

### 2. Preparation/config generation workflow
Why it is useful:
- MiroFish has a dedicated configuration generator instead of forcing the operator to handcraft every runtime input.
- This is useful for the adjacent systems, especially `world_runtime`.

Why it fits:
- The project already values explicit packets.
- A bounded preparer that derives a safe seed/config from existing simulation outputs would reduce friction.

Where it should land:
- `world_runtime/`
- possibly `execution_integration/` for proposal-preparation helpers

Adoption level:
- useful next

Important constraint:
- Generated config must stay inspectable and reviewable.
- It should not silently invent authoritative state.

### 3. Rich progress and run-status surfaces
Why it is useful:
- MiroFish invests heavily in progress files, run-state tracking, and stage visibility.
- That is very useful for the adjacent runtime systems.

Why it fits:
- The main Simulation Layer already has strong artifacts.
- The adjacent systems still have simpler operational surfaces.

Where it should land:
- `world_runtime/`
- `execution_integration/`
- `learning_pipeline/`

Adoption level:
- useful next

### 4. Report workflow that separates planning from drafting
Why it is useful:
- MiroFish’s report path explicitly plans report structure before generating it.
- That pattern is useful for longer-form synthesis from simulation runs and learning history.

Why it fits:
- This repo already has strong JSON outputs.
- A structured markdown or operator-brief layer could be improved with outline-first generation.

Where it should land:
- likely outside core Simulation Layer semantics
- possibly in a future reporting/briefing helper under docs or a separate non-core package

Adoption level:
- useful later

Important constraint:
- Do not replace structured JSON artifacts with narrative-first reporting.
- Narrative should remain downstream of the structured outputs.

### 5. Human-readable step artifacts and file organization discipline
Why it is useful:
- MiroFish operationalizes stage outputs clearly.
- This matches the repo’s recent reorganization and artifact discipline.

Why it fits:
- It can improve developer/operator clarity without changing simulation semantics.

Where it should land:
- top-level docs
- adjacent package CLIs
- artifact naming conventions

Adoption level:
- useful next

## Features To Use Next
These are the highest-value reference-derived additions for this repo.

### Priority A
Lightweight copied-state actor relationship graph

Use source ideas from:
- OASIS `agent_graph`

Why:
- strongest next realism gain for bounded actor-society behavior
- improves explainability and trace quality

Target packages:
- `simulation_layer`
- `world_runtime`

### Priority B
Bounded world-runtime step controls with explicit interventions and activation sets

Use source ideas from:
- OASIS environment lifecycle and env actions

Why:
- makes `world_runtime` more inspectable and less monolithic

Target packages:
- `world_runtime`

### Priority C
World-runtime preparation/config builder

Use source ideas from:
- MiroFish simulation config generation workflow

Why:
- lowers operator friction
- makes the adjacent runtime system easier to use safely

Target packages:
- `world_runtime`

### Priority D
Run-state/progress manifests across adjacent systems

Use source ideas from:
- MiroFish simulation runner state tracking

Why:
- good operational improvement with little architecture risk

Target packages:
- `world_runtime`
- `learning_pipeline`
- `execution_integration`

### Priority E
Counterfactual replay fixture corpus

Use source ideas from:
- OASIS alignment/counterfactual experiment framing

Why:
- best next calibration maturity improvement

Target packages:
- `simulation_layer`
- `learning_pipeline`

## Features To Use Later

### 1. Interview/probing surfaces for sandbox entities
Usefulness:
- strong explainability feature

Why later:
- not core to current decision-support path
- easy to overgrow into a chat layer

### 2. Outline-first operator brief generation
Usefulness:
- good for larger learning-history or cross-run synthesis

Why later:
- current structured outputs already solve the essential product need

### 3. Richer ecosystem event injection
Usefulness:
- can improve world-runtime realism

Why later:
- only after explicit step controls and relationship graph exist

## Features To Explicitly Avoid

### 1. OASIS-scale platform/database simulation inside `simulation_layer`
Do not import:
- platform/database-heavy runtime assumptions
- recommendation-system simulation complexity
- social platform product semantics

Reason:
- wrong mission
- too heavy
- architecture drift

### 2. MiroFish-style giant all-in-one prediction product architecture inside this repo’s core
Do not import:
- a monolithic product runtime into `simulation_layer`
- report-agent orchestration into the decision engine
- UI-driven assumptions into core contracts

Reason:
- this repo intentionally separated adjacent systems to avoid that collapse

### 3. Open-ended agent society inside Simulation Layer
Do not import:
- unbounded emergent runtime into the copied-state shadow engine

Reason:
- violates stop-lines
- weakens inspectability

## Proposed Adoption Order

### Phase A
Actor relationship graph for copied-state external actors

Deliverables:
- new contracts
- graph-aware actor-society summaries
- tests and goldens

### Phase B
World runtime step/intervention model

Deliverables:
- explicit step actions
- activation-set support
- better cycle summaries

### Phase C
World runtime config-preparation helper

Deliverables:
- reviewable seed/config builder
- CLI path
- artifact schema

### Phase D
Adjacent-system progress manifests

Deliverables:
- `run_state.json`-style artifacts
- consistent status schema
- CLI output inventory docs

### Phase E
Counterfactual replay corpus and learning upgrades

Deliverables:
- replay fixtures
- richer calibration comparison views
- learning-pipeline proposal hooks

## File-Level Landing Zones

### `simulation_layer`
Good future landing zones:
- `contracts/` for graph/action contract additions
- `modeling/` for actor relationship logic
- `outputs/` for richer actor graph summaries
- `examples/` for counterfactual replay fixtures

### `world_runtime`
Good future landing zones:
- explicit step/intervention structures
- progress manifests
- config/seed preparation helpers

### `learning_pipeline`
Good future landing zones:
- replay-based learning proposals
- calibration corpus summaries

### `execution_integration`
Good future landing zones:
- better handoff progress/status surfaces only

## Calling-Code Impact To Track
If these features are implemented later, the following will need explicit update tracking:

- CLI argument changes
- schema artifacts under [artifacts/schemas](C:/Users/User/projects/simulation/artifacts/schemas)
- checked-in goldens under [artifacts/goldens](C:/Users/User/projects/simulation/artifacts/goldens)
- test mirrors under [tests](C:/Users/User/projects/simulation/tests)
- operator docs in:
  - [README.md](C:/Users/User/projects/simulation/README.md)
  - [docs/runbooks/OPERATOR_RUNBOOK.md](C:/Users/User/projects/simulation/docs/runbooks/OPERATOR_RUNBOOK.md)
  - [docs/architecture/SIMULATION_LAYER_PRODUCT_BOUNDARY.md](C:/Users/User/projects/simulation/docs/architecture/SIMULATION_LAYER_PRODUCT_BOUNDARY.md)

Nothing in future adoption should be allowed to bypass:

- contract updates
- schema updates
- golden regeneration
- regression tests

## Recommended Immediate Next Task
If we continue from this plan, the best next step is:

1. create a bounded implementation plan for copied-state actor relationship graphs
2. keep the change inside `simulation_layer/contracts`, `simulation_layer/modeling`, and `simulation_layer/outputs`
3. do not mix that step with runtime controls or report-generation improvements yet

That is the cleanest high-value feature extraction from OASIS that still fits the project’s current architecture.
