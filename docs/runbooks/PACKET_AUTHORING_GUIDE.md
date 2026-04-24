# Packet Authoring Guide

This guide is the fastest safe way to author a Simulation Layer packet without starting from the full rich example.

## Start With The Minimal Packet

Write the smallest valid packet template:

```powershell
python -m simulation_layer write-example --output packet.json --mode minimal
```

This gives you a valid `SimulationPacket` with:

- one explicit decision question
- one bounded copied-state snapshot
- two candidate scenarios
- shared assumptions
- a stable scoring framework

For most first runs, edit this file instead of the richer full example.

## Edit These Fields First

Change these fields before anything else:

1. `decision_question`
2. `goal.goal_statement`
3. `goal.why_now`
4. `goal.constraints`
5. `goal.success_criteria`
6. `kernel_snapshot.system_status_summary`
7. `kernel_snapshot.current_bottlenecks`
8. `scenarios`
9. `shared_assumptions`

If those are clear, the packet is usually good enough for a first bounded run.

## Minimal Packet Checklist

Keep the minimal packet disciplined:

- use `2` to `4` scenarios
- keep each scenario bounded and named
- make assumptions explicit
- keep the time horizon short and concrete
- prefer one copied-state summary over a giant org dump

Good minimal scenario contrast:

- `Service Probe` vs `Tool Probe`
- `Manual Validation First` vs `Automation First`
- `Narrow Buyer Segment` vs `Broader Exploration`

Bad minimal scenario contrast:

- vague strategy narratives
- overlapping scenarios with no real tradeoff
- speculative worldbuilding with no next test

## When To Use The Full Packet

Use the full template when you already know you need:

- explicit `role_projections`
- explicit `environment_factors`
- richer copied-state context
- more detailed scenario `role_focus` and `environment_focus`
- optional copied-state external actors from the start

Write the full template with:

```powershell
python -m simulation_layer write-example --output packet_full.json --mode full
```

## When To Include External Actors

Only include external actors if they are decision-relevant for the next test.

Minimal external-actor packet:

```powershell
python -m simulation_layer write-example --output packet_with_actors.json --mode minimal --include-external-actors
```

Use this when:

- buyer response could change the ranking
- competitor visibility matters to the next move
- partner support or ecosystem friction is part of the decision

Do not include them just because the feature exists.

## Recommended Authoring Workflow

1. generate a minimal packet
2. replace the example text with your real decision
3. keep scenarios to `2` to `4`
4. run simulation
5. read `operator_brief.md`
6. only enrich the packet if the brief reveals missing context

## Escalation Rule

If the minimal packet produces a weak or obviously under-informed result, enrich in this order:

1. improve scenario clarity
2. improve assumption quality
3. improve copied-state snapshot summary
4. add role projections
5. add environment factors
6. add external actors if truly relevant

Do not jump to the full rich packet unless the simpler packet is genuinely insufficient.

## Related Docs

- [README.md](/C:/Users/User/projects/simulation/README.md)
- [OPERATOR_RUNBOOK.md](/C:/Users/User/projects/simulation/docs/runbooks/OPERATOR_RUNBOOK.md)
- [Examples Index](/C:/Users/User/projects/simulation/docs/examples/README.md)
