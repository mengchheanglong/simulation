# Simulation Layer Vision

## Status
Draft v1 for agent use

## Purpose
The Simulation Layer exists to improve decision clarity before real commitment.

It is a **shadow-decision system**, not a live execution system.
It evaluates candidate plans, organizational behaviors, and environmental assumptions against the current goal by using copied kernel state rather than live state.

Its purpose is to answer questions like:
- Which candidate path appears strongest right now?
- What are the major risks in each path?
- What assumptions are driving the result?
- What information is still missing?
- What is the best next real-world experiment to run?

The Simulation Layer must help the system think more clearly **before** action, without pretending that simulated outcomes are equal to reality.

---

## Core Definition
The Simulation Layer is a shadow-decision system that evaluates candidate plans, organizational behaviors, and environmental assumptions against the current goal using copied Directive Kernel state, then returns structured scenario comparisons, risk maps, and recommended real-world experiments **without executing live work or replacing kernel truth**.

---

## Why This Layer Exists
Directive Kernel can structure work, roles, plans, and execution paths.
Mission Control can render state, summarize it, and provide operator oversight.
Neither of those alone is enough to answer:

- What is likely to happen if we choose path A instead of path B?
- What tradeoffs are hidden inside each choice?
- What kind of failure becomes more likely under each strategy?
- Which plan is stronger under uncertainty?

The Simulation Layer exists to fill that gap.

It gives the system a structured way to rehearse futures before spending real resources.

---

## Relationship To The Full Architecture

### Direction Layer
Owns the top-level goal, constraints, priorities, and success criteria.

### Directive Kernel
Owns:
- org and role intelligence
- routing semantics
- execution semantics
- bounded review semantics
- self-improvement logic

### Simulation Layer
Owns:
- scenario construction
- shadow execution of candidate paths
- uncertainty-aware comparison
- risk mapping
- recommendation of next real-world experiment

### Mission Control
Owns:
- invoking simulation
- rendering simulation results
- comparing scenarios for the operator
- preserving visibility and control

### Memory Layer
Owns:
- assumptions used in past simulations
- simulation outputs
- later reality outcomes
- calibration records that compare predictions with what actually happened

### OpenClaw
Does not own simulation logic.
It may later help the operator query simulation outputs, but it is not the simulation engine.

---

## Primary Design Principle
Simulation must operate on **copied state**, not live state.

That means:
- it may read the current goal
- it may read a kernel snapshot
- it may read known assumptions
- it may read prior outcomes
- it must not directly mutate live execution state
- it must not directly launch real actions
- it must not silently become the source of truth

This is the most important boundary in the entire layer.

---

## What The Simulation Layer Must Do
The Simulation Layer must:
- accept one explicit goal context
- accept a bounded snapshot of current Directive Kernel state
- accept one or more candidate plans or actions
- accept explicit scenario assumptions
- run shadow evaluations of those candidates
- score results with a declared evaluation framework
- return structured outputs suitable for Mission Control
- recommend the next real-world validation step
- record assumptions and prediction outputs for later calibration

---

## What The Simulation Layer Must Not Do
The Simulation Layer must not:
- execute live work
- replace Directive Kernel routing or execution
- overwrite live state
- invent a second queue or workflow system
- pretend predictions are facts
- become a hidden source of authority
- silently optimize toward goals that were not explicitly provided
- absorb Mission Control responsibilities
- absorb Memory responsibilities
- become a generic chat agent
- become a vague storytelling engine with no scoring discipline

---

## Mental Model
The Simulation Layer is a **shadow world**.

It runs possible futures using copied conditions.
It helps the system compare them.
It does not decide reality.
It does not become reality.

The correct loop is:

1. Goal defines direction
2. Directive Kernel proposes candidate plans
3. Simulation Layer evaluates possible futures
4. Mission Control renders results and risks
5. Operator or bounded kernel logic chooses a real next step
6. Reality produces actual outcomes
7. Memory stores the differences between simulated and real outcomes
8. Future simulations improve over time

---

## Core Inputs
The Simulation Layer should consume a **simulation packet**.

## 1. Goal Context
Minimum fields:
- `goalId`
- `goalStatement`
- `whyNow`
- `constraints`
- `successCriteria`
- `timeHorizon`
- `adoptionTarget` if relevant

The goal must be explicit.
No simulation should run against vague or inferred high-level intent alone.

## 2. Kernel State Snapshot
Minimum fields should include only what is needed for reasoning:
- current org or role state
- active capabilities
- current bottlenecks
- current review pressure
- current plan candidates
- current system status summary

This must be treated as a read-only snapshot.

## 3. Scenario Assumptions
Examples:
- resource availability
- market response assumptions
- operator attention assumptions
- time delay assumptions
- cost assumptions
- uncertainty level
- risk tolerance
- reversibility assumptions

Assumptions must be explicit and attached to every scenario result.

## 4. Candidate Actions Or Plans
Examples:
- research-first
- product-first
- service-first
- automation-heavy
- manual-validation-heavy
- narrow-market entry
- broad-market exploration

Simulation should compare bounded candidates, not hallucinate infinite strategy space.

## 5. Scoring Framework
Simulation is weak if scoring is vague.
It must evaluate candidates using a declared framework such as:
- expected progress toward goal
- expected cost
- time-to-signal
- reversibility
- learning value
- operator load
- risk exposure
- long-term leverage

The scoring framework must be visible in the result.

---

## Core Outputs
The Simulation Layer must not return a magic answer.
It must return structured outputs.

## 1. Scenario Summary
For each scenario:
- scenario id
- scenario name
- assumptions used
- time horizon
- confidence estimate
- scoring summary

## 2. Outcome Estimate
For each scenario:
- likely upside
- likely downside
- bottlenecks
- fragile points
- hidden dependencies
- possible second-order effects

## 3. Risk Map
For each scenario:
- what breaks first
- what is most uncertain
- what depends heavily on operator attention
- what creates lock-in
- what reduces reversibility

## 4. Comparison Output
Across scenarios:
- comparative ranking
- why a scenario is favored
- where confidence is weak
- what missing information could change the ranking

## 5. Recommended Next Real-World Experiment
This is the most important output.
Simulation should recommend:
- the smallest next real-world test
- why it reduces uncertainty
- what success/failure would teach the system

This prevents simulation from becoming detached from reality.

---

## Required Output Labels
Every simulation result must carry:
- `assumptions`
- `confidence`
- `evaluationCriteria`
- `reasoningBasis`
- `recommendedValidationStep`

Without these, the output becomes seductive but unreliable.

---

## Internal Module Design
The Simulation Layer should be built as a modular system.

## 1. Scenario Builder
Purpose:
Construct candidate scenarios from the goal and current kernel state.

Responsibilities:
- normalize candidate plans
- build comparable scenario packets
- ensure each scenario is bounded and named
- preserve assumptions per scenario

Non-goals:
- do not execute scenarios here
- do not score here

## 2. Environment Model
Purpose:
Represent external conditions and uncertainty.

Responsibilities:
- encode resource constraints
- encode time delays
- encode uncertainty ranges
- encode market or domain pressures if relevant
- encode randomness where appropriate

Important note:
This should begin simple.
It does not need to be a giant world model in early versions.

## 3. Org And Role Model
Purpose:
Represent how Directive Kernel roles behave inside shadow execution.

Examples:
- strategist prioritizes under constraints
- researcher reduces uncertainty
- builder consumes resources to create output
- tester slows unsafe commitments and improves quality
- evaluator changes path weighting after observed outcomes
- operator role introduces coordination or review bottlenecks

Important rule:
This model should consume a read-only projection of kernel org state.
It must not redefine org truth.

## 4. Outcome Evaluator
Purpose:
Measure what happened in a scenario.

Responsibilities:
- score progress against current goal
- score cost and risk
- score reversibility
- score learning value
- produce structured scenario outputs

Important rule:
Scoring must use declared criteria, not hidden logic.

## 5. Report Generator
Purpose:
Translate raw scenario results into Mission Control-ready outputs.

Responsibilities:
- summarize scenario comparisons
- produce readable risk maps
- produce comparison tables
- generate recommendation objects
- preserve provenance of assumptions and scoring

Important rule:
The output must be designed for operators and agents, not just internal computation.

## 6. Calibration Recorder
Purpose:
Track how simulated outcomes compare to later real-world outcomes.

Responsibilities:
- store scenario assumptions
- store predicted outcomes
- link later real outcomes
- calculate calibration gaps
- improve future simulation confidence estimates

This is what prevents the Simulation Layer from remaining permanently naive.

---

## Simulation Maturity Path
The Simulation Layer should mature in phases.
Do not begin with a giant social simulation or a rich world model.

## Simulation v0 — Branch Comparison Engine
Purpose:
Compare a small set of candidate plans.

Capabilities:
- 2 to 5 candidate scenarios
- simple rule-based or weighted evaluation
- uncertainty ranges
- ranked outputs
- risk summaries
- next real-world experiment recommendation

This version is enough to answer:
- Which path should we test next?
- Why?
- What makes it risky?

This should be the first real version.

## Simulation v1 — Role Interaction Simulator
Purpose:
Include internal role dynamics and coordination effects.

Capabilities:
- role-driven shadow behavior
- org bottleneck modeling
- coordination costs
- review pressure effects
- better representation of operator load and organizational friction

This is where Directive Kernel org state starts to matter much more.

## Simulation v2 — Environment + Agent Society Simulation
Purpose:
Model richer environments and external actors.

Possible capabilities:
- competing actors
- ecosystem response
- market dynamics
- many-agent external environments
- emergent multi-actor behavior

Warning:
This is expensive, easy to overbuild, and easy to misread.
Do not start here.

---

## Recommended First Version
The first real version should be **Simulation v0**.

It should:
- take one goal
- take one kernel snapshot
- take 2 to 5 candidate plans
- compare them using explicit criteria
- return ranked scenarios, risk maps, confidence levels, and one recommended next experiment

This is the smallest version that provides genuine strategic value.

---

## Example Flow

## Example Goal
Build a sustainable research-driven business.

## Directive Kernel Proposes Candidate Plans
- Scenario A: service-first to create cash flow
- Scenario B: tool-first to create leverage
- Scenario C: mixed mode to balance risk and speed

## Simulation Layer Evaluates
Across a 3-month and 6-month horizon, it estimates:
- time to first useful signal
- operator strain
- decision debt
- market validation speed
- long-term leverage
- reversibility
- failure points

## Mission Control Displays
- scenario comparison
- top risks
- confidence ranges
- recommended next real-world test

## Real Next Step
For example:
- interview 5 likely users
- ship one narrow prototype
- run one service offer experiment

This keeps the loop grounded:
**simulate -> choose -> validate -> learn -> update**

---

## Memory and Learning Requirements
The Simulation Layer must not only produce outputs.
It must also preserve learning.

For every simulation run, record:
- assumptions used
- candidate scenarios
- predicted outcomes
- chosen recommended experiment
- later observed real-world outcomes
- delta between prediction and reality

This creates a calibration history.
Without this, the Simulation Layer remains a story generator.
With this, it can become a learning system.

---

## Mission Control Integration Requirements
Mission Control should treat simulation as a callable layer that returns structured outputs.

Mission Control should be able to:
- invoke simulation for a selected goal and kernel snapshot
- compare multiple simulation runs
- display scenario rankings
- display assumptions and confidence
- display recommended next experiments
- show calibration history later

Mission Control must not:
- reinterpret simulation as kernel truth
- let simulation silently mutate host workflows
- let simulation become hidden execution control

---

## Directive Kernel Integration Requirements
Directive Kernel should be able to provide:
- current goal packet or compatible goal data
- current org and capability projection
- current candidate plan set
- current bottleneck and review summary

Directive Kernel should not be replaced by simulation.
Simulation consumes a bounded projection of kernel state.
Kernel remains the owner of execution truth.

---

## Agent Guidance
Agents working on the Simulation Layer should follow these rules.

## Rule 1
Do not build a live executor.

## Rule 2
Do not mutate kernel state during simulation.

## Rule 3
Always attach assumptions to outputs.

## Rule 4
Always attach confidence estimates.

## Rule 5
Always recommend one next real-world experiment.

## Rule 6
Prefer bounded comparators over giant emergent worlds in early versions.

## Rule 7
Do not invent hidden scoring logic.
Scoring must be inspectable.

## Rule 8
Do not confuse scenario ranking with truth.

## Rule 9
Preserve calibration data for later improvement.

## Rule 10
Design outputs for Mission Control readability from the beginning.

---

## Anti-Goals
The Simulation Layer is not being built to:
- make the system look intelligent through narrative alone
- replace research or validation
- create a complete social world simulator on day one
- manage memory
- manage live execution
- become a chat-first agent layer
- become a fantasy prediction engine with no accountability

---

## Recommended Data Contracts
These are conceptual, not final implementation contracts.

## SimulationPacket
Contains:
- goal context
- kernel snapshot reference or inlined snapshot
- candidate scenarios
- shared assumptions
- scoring framework
- time horizon

## ScenarioResult
Contains:
- scenario id
- assumptions
- confidence
- scoring summary
- outcome estimate
- risk map
- recommended next experiment

## SimulationComparison
Contains:
- compared scenarios
- ranking
- main reason for preference
- uncertainty notes
- missing information

## CalibrationRecord
Contains:
- simulation run id
- scenario id
- original assumptions
- predicted outcome summary
- actual outcome summary
- calibration delta
- later confidence adjustment notes

---

## Success Criteria For Early Versions
The Simulation Layer is successful when:
- it helps choose among bounded candidate paths
- it makes assumptions visible
- it surfaces major risks before commitment
- it recommends useful real-world experiments
- later reality can be compared against predictions
- it improves operator clarity without stealing authority from Directive Kernel

---

## Failure Modes To Watch
Common failure modes include:
- building too much environment complexity too early
- vague scenario narration without explicit scoring
- forgetting calibration
- using live state instead of copied state
- allowing simulation outputs to silently steer execution
- treating confidence as certainty
- making the layer impressive rather than useful

Agents should explicitly resist these failure modes.

---

## Final Vision
The Simulation Layer should become a disciplined foresight engine for the broader system.
It should help the system reason under uncertainty, compare futures before commitment, and convert abstract strategy into better real-world experiments.

It must remain bounded.
It must remain inspectable.
It must remain accountable to reality.

If built correctly, it will not replace execution.
It will make execution smarter.
