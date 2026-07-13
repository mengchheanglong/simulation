# Pilot Packet Templates

Use these when authoring calibration-pilot decisions. Prefer `ask` / `simulate_decision` over hand-built full packets.

## Shared defaults

- Framework: `lean_validation` unless the decision is research-ranking (`research_priority`), irreversible rollout (`enterprise_rollout`), or hire/commit (`hire_decision`)
- Candidates: 2–4 paths
- Each path needs one **core assumption** you are actually betting on
- Success criteria: 1–2 observable outcomes within the time horizon
- Constraints: real limits (time, budget, “no new engine depth”, etc.)
- Time horizon: usually `14d` or `30d`

## Template A — Next validation experiment

**Question shape:** Which validation experiment should we run next?

```bash
python -m simulation_layer ask \
  "Which validation experiment should we run next for <goal>?" \
  --candidates \
    "Path A:<core assumption A>" \
    "Path B:<core assumption B>" \
    "Path C:<core assumption C>" \
  --output-dir runs/pilot_YYYYmmdd_<short_slug> \
  --framework lean_validation
```

Python:

```python
from simulation_layer.examples import simulate_decision

run = simulate_decision(
    decision_question="Which validation experiment should we run next for <goal>?",
    candidates=[
        {"name": "Path A", "core_assumption": "..."},
        {"name": "Path B", "core_assumption": "..."},
        {"name": "Path C", "core_assumption": "..."},
    ],
    success_criteria=["one credible signal within 14 days"],
    constraints=["low operator load"],
    framework="lean_validation",
)
run.to_run_dir("runs/pilot_YYYYmmdd_<short_slug>")
```

## Template B — Process / operating-system choice

**Question shape:** How should we fix a recurring operating miss?

Good for: outcome recording, authoring friction, review cadence, checklist vs tooling.

Use the same `ask` / `simulate_decision` shape. Keep at least one **low-engineering process** candidate so the model can prefer discipline over features when that is correct.

## Template C — Scope / domain choice

**Question shape:** What should the remaining work/pilot focus on?

Use `research_priority` when the goal is learning/comparability more than shipping speed.

```bash
python -m simulation_layer ask \
  "What decision domain should the remaining pilot decisions use?" \
  --candidates \
    "Stay on current domain:<assumption>" \
    "Switch domain:<assumption>" \
    "Mix domains:<assumption>" \
  --output-dir runs/pilot_YYYYmmdd_domain \
  --framework research_priority
```

## Template D — Build vs wait vs pilot

**Question shape:** What should we do before the next evidence lands?

Always include:

1. a **process/pilot** path
2. a **small engineering** path
3. an optional **polish/UX** path

This matches Decisions 001–002 and keeps the system from defaulting to feature work.

## After every run (2 minutes)

1. Read `operator_brief.md`
2. Log the decision in `docs/runbooks/CALIBRATION_PILOT_LOG.md`
3. Fill the **Outcome Stub** immediately (see pilot log checklist)
4. Set the 30-day check date
5. Only then move on
