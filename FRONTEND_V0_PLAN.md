# FRONTEND_V0_PLAN

## 1. Executive summary

The repo is already strong enough to support a standalone frontend without broad backend redesign. The key backend truth is that the product already has:

- a canonical minimal packet path via `python -m simulation_layer write-example --mode minimal`
- a canonical run path via `python -m simulation_layer run --input packet.json --output-dir out --with-calibration`
- a canonical human-facing artifact via `operator_brief.json` and `operator_brief.md`
- a canonical machine-facing artifact via `agent_decision_contract.json`
- stable drilldown artifacts via `decision_summary.json`, `risk_review.json`, `mission_control_bundle.json`, `mission_control_history_view.json`, `mission_control_bundle_comparison.json`, and `calibration_follow_up.json`

That means the standalone frontend should not invent a new product direction. It should turn the existing artifact-first system into an operator-first decision-support surface.

The best frontend v0 is therefore:

- a standalone local dashboard
- centered on one primary operator brief
- backed by the existing file-based CLI and artifact contracts
- connected through a very thin local adapter for job launch, status, file discovery, and artifact reads
- explicitly not a world-simulation UI, chat surface, Mission Control replacement, or live execution console

The single most important frontend outcome is to make the fastest correct operator loop obvious:

1. start from a minimal packet or guided template
2. run the simulation
3. land on the operator brief first
4. inspect comparison, risk, calibration, history, and bundle drilldowns only when needed

## 2. What the standalone frontend is for

The standalone frontend is for making the current Simulation Layer usable as a disciplined decision-support product rather than a directory of JSON outputs.

Its job is to:

- reduce packet authoring friction
- make the run flow legible
- make the operator brief the default first read
- make deeper artifacts navigable without making them equal-status entrypoints
- support a real calibration pilot with less file-hunting

It is not for:

- simulating a living world on screen
- showing off multi-agent theater
- operating adjacent execution systems
- replacing CLI or artifacts as the source of truth

Repo truth says the frontend should connect to the existing backend reality, not replace it:

- the current core is a file-based Python CLI, not an HTTP service
- the current release surface is artifact-based JSON and Markdown
- the current docs already define canonical operator and agent paths
- the current goldens already provide fixture-quality frontend inputs

Conclusion: the frontend should be a local operator shell over existing artifacts, not a new platform with its own business logic.

## 3. Who it serves first

The frontend should serve the technical operator first.

That primary user is best described as:

- an operator choosing among bounded candidate paths
- a strategist or researcher making real-world validation decisions
- someone comfortable with explicit assumptions, structured packets, and calibration

Secondary users:

- internal researchers reviewing scenario comparisons
- product/strategy collaborators reading briefs and history
- agents that may open the UI for context, but should still consume `agent_decision_contract.json` directly as their primary contract

The frontend should not optimize first for:

- casual users
- public demo audiences
- operators expecting live orchestration controls
- users who want a generic conversational assistant

## 4. What the frontend must preserve architecturally

The frontend belongs to product surface and output consumption, not engine logic.

It should affect:

- output/report formatting presentation
- packet authoring UX
- result navigation
- calibration workflow usability

It should not affect:

- scoring logic
- scenario evaluation semantics
- copied-state boundaries
- adjacent package responsibilities

Boundary audit:

- It must not turn the product into a live simulation world UI.
- It must not imply live execution or operational control.
- It must not create hidden autonomy through background decision loops.
- It must not replace Mission Control.
- It must not pull `world_runtime`, `execution_integration`, or `learning_pipeline` into the default operator story.
- It must not require a second orchestration layer in the frontend.

Practical rule: the frontend may launch the existing CLI, poll job state, and render finished artifacts. It may not become a planner, agent runtime, or execution coordinator.

## 5. What to borrow from MiroFish/OASIS vs what to reject

### What to borrow

| Reference | Borrow | Why it fits |
|---|---|---|
| MiroFish | staged workflow framing | Useful for making the operator path legible as a sequence rather than a pile of artifacts |
| MiroFish | clear run-status surfaces | Helpful because Simulation Layer runs are CLI jobs that benefit from visible status and progress |
| MiroFish | split workbench layout as an optional drilldown pattern | Good for keeping the primary brief visible while exposing deeper analysis beside it |
| MiroFish | strong report packaging with one main narrative area and secondary panels | Aligns with `operator_brief` first, drilldowns second |
| OASIS | explicit docs and example-driven onboarding | Useful for help surfaces, examples index, and guided first-run flow |
| OASIS | clear feature/use-case boundaries | Helpful for communicating what the product is and is not |

### What to reject

| Reference | Reject | Why it conflicts |
|---|---|---|
| MiroFish | graph-first product identity | Simulation Layer is decision-support first, not environment-theater first |
| MiroFish | five-step world-building pipeline as the default UX | Our canonical path is shorter: minimal packet, run, brief |
| MiroFish | interaction/chat stage as a core product phase | Chat is explicitly out of scope for frontend v0 |
| MiroFish | upload-seed-material framing as the main input metaphor | Simulation Layer starts from structured packets, not unbounded world-seed ingestion |
| OASIS | large-scale social/world simulation framing | This repo is not a social simulation product |
| OASIS | platform/action-space control surfaces | Those imply runtime interaction semantics the product should not foreground |
| Both | "parallel world" or future-prediction theater branding | It weakens disciplined decision-support identity and overstates certainty |

The references should influence presentation discipline, not architecture, branding, or product identity.

## 6. Recommended frontend v0 scope

The smallest safe standalone frontend v0 should include:

- a home/start surface
- a guided minimal packet authoring flow
- a run launcher and run-status surface
- a default operator brief result page
- a single-run analysis surface for scenario comparison and risk
- a history surface for prior runs and optional cross-run comparison
- a calibration surface for observed outcomes entry and follow-up view
- a bundle drilldown surface for advanced inspection

The frontend should expose:

- the minimal packet fields operators actually need first
- run status
- operator brief fields
- scenario ranking and risk summaries
- calibration readiness and follow-up actions
- history and change-over-time views
- direct links to deeper artifacts

The frontend should hide by default:

- raw schemas
- goldens
- manifests
- verbose shadow traces
- lineage internals
- raw bundle internals
- adjacent system controls

Repo-aware judgment: v0 does not need new simulation features. It needs better access to the features that already exist.

## 7. Proposed page/route structure

Use a small route tree with one obvious primary path and optional drilldowns.

| Route | Primary purpose | Primary artifact/data source | What the user should do there | What should be intentionally omitted |
|---|---|---|---|---|
| `/` | Overview / start surface | recent run summaries from run registry, docs links | start a new run, reopen a recent run, understand the product boundary | no giant artifact browser, no adjacent systems, no chat |
| `/new` | Guided packet authoring | minimal packet template derived from `example_minimal_simulation_packet.json` and schema-aware help | author or edit a minimal packet, choose 2-4 scenarios, launch run | no full raw packet editor by default, no rich-world builder |
| `/runs/:runId` | Run status and redirect to the default result surface | local adapter run status + `operator_brief.json` once available | watch status, then land on the brief automatically | no graph theater, no micro-step simulation playback |
| `/runs/:runId/brief` | Primary operator brief | `operator_brief.json`, optional `operator_brief.md` | answer "what should we test next and why?" | no raw JSON-first layout, no equal-status side pages competing with the brief |
| `/runs/:runId/analysis` | Single-run scenario comparison and risk | `decision_summary.json`, `risk_review.json`, selected fields from `mission_control_bundle.json` | compare scenarios, inspect confidence, assumptions, watchpoints, and signal windows | no verbose trace browser as the default |
| `/runs/:runId/calibration` | Calibration follow-up for a run | `calibration_records.json`, observed outcomes input, `calibration_follow_up.json`, `calibration_report.json` | record observed outcomes, see readiness and follow-up actions | no research lab analytics wall, no pilot-wide dashboard overload |
| `/history` | Cross-run history and compare entry | `mission_control_history_view.json`, run registry, bundle summaries | review recent runs, trends, and choose runs to compare | no raw directory listing |
| `/history/compare` | Cross-run comparison | `mission_control_bundle_comparison.json`, `decision_change_review.json` | compare baseline vs latest and see recommendation/risk deltas | no multi-run world map or runtime replay |
| `/runs/:runId/bundle` | Advanced drilldown | `mission_control_bundle.json` | inspect the full run package when the brief is insufficient | no expectation that this is the first place to read |

Implementation note: `/runs/:runId/brief`, `/analysis`, `/calibration`, and `/bundle` can be tabs under a shared run layout.

## 8. Canonical operator journey

The canonical frontend operator journey should be:

1. open `/`
2. choose `New Run`
3. start from the minimal packet path, not the full rich packet
4. answer the decision question, goal, constraints, copied-state summary, 2-4 scenarios, and explicit assumptions
5. launch the run
6. wait on a simple status surface
7. land on `/runs/:runId/brief` automatically
8. read, in order:
   - decision question
   - recommended path
   - why it wins
   - confidence and caveats
   - top assumptions
   - top watchpoints
   - missing information
   - recommended next real-world validation step
9. open analysis only if the brief is not enough
10. later record observed outcomes and review calibration follow-up
11. use history and compare only after multiple runs exist

This path should be the center of the product. Everything else is support.

## 9. Frontend architecture recommendation

### Recommended v0 architecture

Use:

- a lightweight TypeScript SPA for the UI
- a thin local Python adapter for filesystem access, run launching, and artifact reads
- the existing CLI and artifact contracts as the real backend

Recommended structure:

- `frontend/` for the standalone UI
- `frontend_adapter/` or similar for the local API layer
- a canonical local runs workspace such as `runs/<run_id>/...`

### Why a thin local adapter is needed

The repo is not currently an HTTP product. It is a file-based CLI. A browser app cannot safely do the following alone:

- spawn `python -m simulation_layer ...`
- manage background run state
- read arbitrary local files
- build history and comparison artifacts on demand

The adapter should stay thin and local-only. Its job is not to reimplement simulation logic. Its job is to:

- generate minimal packet templates
- save packet drafts
- launch the existing CLI commands
- poll subprocess status
- expose artifact files as JSON/Markdown payloads
- standardize run discovery
- optionally call existing compare/history/calibration commands when the UI needs them

### Recommended adapter behavior

The adapter should:

- treat the filesystem as the source of truth
- store each run in a dedicated directory
- keep a tiny run registry for discovery
- call existing package functions or CLI-equivalent code paths
- never add a database unless the file model proves insufficient

Minimum useful endpoints:

- `POST /api/packet-templates/minimal`
- `POST /api/runs`
- `GET /api/runs`
- `GET /api/runs/:runId/status`
- `GET /api/runs/:runId/artifacts/:artifactName`
- `POST /api/runs/:runId/observed-outcomes`
- `POST /api/history/build`
- `POST /api/compare`

### Recommended frontend data-loading strategy

- Load the brief first on result routes.
- Lazy-load analysis, calibration, and bundle data only when those tabs open.
- Poll run status while a subprocess is active.
- Cache recent runs and bundle summaries locally in the client.
- Use checked-in goldens from `artifacts/goldens` as fixture inputs during UI development and regression testing.

### Why the repo is already ready enough

The repo already has the essential frontend-facing contracts:

- `operator_brief.json`
- `agent_decision_contract.json`
- `mission_control_bundle.json`
- `mission_control_history_view.json`
- `mission_control_bundle_comparison.json`
- `calibration_follow_up.json`
- golden examples for all of the above

That is enough for v0. The main missing layer is transport and workflow glue, not simulation redesign.

## 10. How frontend work aligns with the already recommended next tasks

### `operator_brief`

This already exists and should become the center of the frontend immediately.

Frontend impact:

- make `/runs/:runId/brief` the default landing page
- design all top-level hierarchy around the `operator_brief` fields
- use the brief as the summary source for cards, history previews, and compare previews

Judgment:

- can happen now
- should not wait for new backend invention

### `minimal packet mode`

This already exists and should become the canonical input contract for frontend v0.

Frontend impact:

- guided packet authoring should map to the current minimal packet shape
- frontend should not invent a second packet schema

Judgment:

- can happen now
- frontend depends on treating the minimal packet as canonical

### `guided packet/template flow`

This is partly docs today and should become a first-class frontend capability.

Frontend impact:

- `/new` should be the UI embodiment of the packet authoring guide
- the examples index should be used as support material, not the main editing surface

Judgment:

- should happen alongside frontend work
- this is one of the highest-ROI parts of frontend v0

### `canonical agent contract`

This already exists and should stay separate from the operator-first UI.

Frontend impact:

- allow viewing or exporting `agent_decision_contract.json`
- do not make the operator experience machine-contract-first

Judgment:

- does not block frontend
- should remain parallel and additive

### `calibration pilot`

The frontend can materially help this by reducing friction in:

- observed outcome entry
- follow-up review
- run history inspection

Judgment:

- should begin shortly after the first usable frontend brief flow exists
- should inform the second frontend iteration
- should not be blocked by full history/compare polish

## 11. What should happen before frontend implementation

Before coding starts, do these small but important things:

1. Freeze the frontend-facing artifact set for v0.
   Use `operator_brief.json`, `decision_summary.json`, `risk_review.json`, `mission_control_bundle.json`, `calibration_follow_up.json`, `mission_control_history_view.json`, and `mission_control_bundle_comparison.json` as the main UI contract surface.

2. Define one canonical local run workspace convention.
   The frontend needs discoverable run directories and predictable artifact locations.

3. Define the thin adapter boundary in writing.
   Decide exactly which actions the adapter supports and confirm that it only wraps existing CLI/artifact flows.

4. Choose the frontend development fixtures.
   Use the checked-in goldens as the initial UI dataset so the UI can be built and reviewed before process-launch plumbing is complete.

5. Confirm the default operator hierarchy.
   The brief must remain first, analysis second, calibration/history third, bundle last.

6. Explicitly omit adjacent systems from v0.
   `world_runtime`, `execution_integration`, and `learning_pipeline` should not leak into the default frontend story.

No broad backend redesign is required before frontend work. The current backend already supports the essential product flow.

## 12. What should not be built in v0

Do not build:

- chat
- agent interview surfaces
- a world runtime UI
- live execution control
- approval or handoff controls into Directive Kernel
- a giant artifact browser as the home page
- an interactive actor-world or relationship map as the default experience
- Mission Control-wide control-plane features
- client-side editable scoring logic
- client-side scenario simulation logic
- a second packet schema
- multi-user SaaS complexity

If a proposed UI feature makes the product feel like an autonomous prediction machine instead of disciplined decision support, it should be rejected.

## 13. Major frontend simplifications that would help most

### Simplification 1: make the operator brief the center of gravity

Everything should point back to one primary question:

- what path should we test next, why, under what assumptions, and what should we validate next?

That means:

- the brief is the default first page
- recent runs preview from brief fields
- history summaries use brief-level metadata
- analysis tabs elaborate the brief instead of competing with it

### Simplification 2: make minimal packet authoring the only obvious start path

The input experience should default to:

- one guided minimal path
- one optional "open full JSON" escape hatch

It should not default to:

- many authoring modes
- raw full-packet editing
- open-ended world seeding

### Simplification 3: use one drilldown pattern everywhere

Use a consistent progression:

- brief
- analysis
- calibration
- bundle

Do not create many equal-status result pages with different top-level navigation models.

## 14. Recommended implementation sequence

### Phase 0: contract and adapter preparation

- freeze the v0 frontend artifact set
- define run workspace conventions
- define the thin local adapter contract
- wire UI development to goldens first

### Phase 1: operator-first shell

- build `/`
- build `/new`
- build `/runs/:runId` status flow
- build `/runs/:runId/brief`

Success condition:

- an operator can create a minimal packet, run it, and read the brief without touching raw files

### Phase 2: single-run drilldowns

- build `/runs/:runId/analysis`
- build `/runs/:runId/bundle`
- lazy-load deeper artifacts

Success condition:

- the brief remains primary, but a technical operator can inspect ranking, risk, assumptions, and bundle context when needed

### Phase 3: calibration support

- build `/runs/:runId/calibration`
- add observed outcomes entry
- render `calibration_follow_up.json` clearly

Success condition:

- a real calibration loop is materially easier than the current file-by-file process

### Phase 4: history and cross-run comparison

- build `/history`
- build `/history/compare`
- support compare and review flows from existing bundle/history artifacts

Success condition:

- an operator can see how recommendations changed across runs without manual artifact assembly

### Phase 5: pilot-informed refinement

- run the narrow calibration pilot
- measure whether the main bottleneck is packet authoring, brief clarity, provenance, or calibration interpretation
- refine the frontend based on that evidence

Wait until after the pilot to consider:

- richer provenance views
- more sophisticated visualizations
- broader analytics surfaces

## 15. Stop-lines and architectural protections

The frontend must stop and call out the issue if proposed work would:

- add execution controls that look like real operational authority
- trigger adjacent systems by default from the Simulation Layer UI
- represent copied-state outputs as live truth
- make graph, actor, or world views the primary product surface
- add a chat-first interaction model
- create hidden background decision loops
- require frontend-only packet semantics that diverge from the stable contracts
- demote the operator brief from the default first read
- turn the standalone frontend into Mission Control by scope creep

The core protection rule is simple:

The frontend may improve decision clarity before real commitment.
It may not blur the line between simulation, execution, and authority.
