# Simulation Layer Stable Product Boundary

## Purpose

Simulation Layer exists to improve decision clarity before real commitment.

It evaluates bounded candidate futures from copied state and returns structured decision support artifacts.

## What It Does Today

- consumes explicit simulation packets with goal, copied kernel snapshot, assumptions, scenarios, and scoring framework
- performs deterministic bounded branch comparison
- models copied-state role interaction constraints and copied-state environment pressure
- can optionally model copied-state external actors, projected responses, bounded actor-society interaction cycles, and response-aware propagation in bounded mode
- produces uncertainty-aware scenario outputs and projected signal windows
- executes deterministic shadow traces with bounded branch divergence and bounded adaptive phase carryover
- recommends one next real-world validation step
- supports calibration record update and calibration reporting, including external actor response comparison against observed outcomes
- produces Mission Control-friendly bundles and cross-run bundle comparisons

## Required Inputs

Minimum required packet inputs:

- goal context
- copied kernel snapshot
- 2-5 bounded scenarios
- explicit assumptions
- scoring framework

Optional but supported:

- role projections in kernel snapshot
- environment factors in kernel snapshot
- scoring config override file

## Guaranteed Outputs

For a standard run, Simulation Layer guarantees production of:

- simulation_result artifact
- compact and verbose reports
- decision summary and risk review
- run lineage index
- mission control bundle

When calibration update/report commands are run, it also guarantees:

- updated calibration records
- calibration report
- calibration follow-up view

For multi-run operations, it guarantees:

- run history view
- mission control bundle comparison

The primary stable release artifacts are:

- simulation_result.json
- decision_summary.json
- risk_review.json
- mission_control_bundle.json
- mission_control_history_view.json
- mission_control_bundle_comparison.json
- decision_change_review.json
- calibration_report.json
- calibration_follow_up.json

Derived helper outputs such as `summary.json`, `report_summary.json`, and manifest files are intentionally secondary.

## What It Explicitly Does Not Do

- execute live tasks
- enqueue or orchestrate live workflows
- mutate Directive Kernel live state
- replace Mission Control rendering responsibilities
- claim simulation outcomes as reality
- run open-ended autonomous agent societies

## Determinism And Bounds

The current implementation is designed for deterministic behavior under fixed inputs and config:

- bounded scenario count
- bounded phase progression
- bounded branch outcomes (`early_signal`, `assumption_failure`)
- bounded adaptive propagation deltas and status (`none`, `applied`, `capped`)
- optional bounded external actor modeling behind an explicit feature flag
- bounded external actor-society interaction cycles over a small copied-state actor set

## Current Finish Definition

Simulation Layer is considered release-strong when all are true:

- v0, v1, and bounded v2 capabilities are stable
- adaptive propagation is implemented and visible in artifacts
- external actor response modeling and calibration are implemented and visible in artifacts
- bounded actor-society interaction runtime is implemented and visible in artifacts
- calibration/report/bundle flow is stable
- schemas and checked-in goldens match implementation
- docs and operator runbook are current
- architecture boundaries remain intact

## Out Of Scope For Current Finish

- recursive or emergent many-agent external-world runtime is not part of the current stable boundary
- unbounded agent-society simulation remains out of scope even though bounded external actor modeling is implemented
