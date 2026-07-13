# OASIS Real-Decision Gate Report

## Verdict

**Proceed with CAMEL/OASIS as an external opt-in second-opinion artifact, but do not wire it into default Simulation Layer runs yet.**

The adapter produced useful social/stakeholder objections on real Simulation Layer decision contracts. The value is not that it changes the core ranking automatically; the value is that it pressure-tests the recommended next action and often says **pause/narrow before building**.

## Boundary

This gate used existing `agent_decision_contract.json` artifacts as input.

No default workflow integration was added.

The tested path remains:

```text
agent_decision_contract.json
  -> scripts/oasis_second_opinion_smoke.py
  -> social_reaction_second_opinion.json
```

## Adapter improvement discovered during this gate

The first real-decision batch technically passed, but the seed was too thin: it only included the question and scenario id. That made the reactions less useful.

The adapter was updated to extract richer contract context:

- decision question
- recommendation label
- confidence label and score
- key reasons
- top assumptions
- deduplicated fragile blockers
- missing information
- recommended validation action

This made the synthetic reactions much more critical and workflow-relevant.

## Token-budget finding

Short direct questions worked at `--max-tokens 700`.

Full `agent_decision_contract.json` inputs need a safer budget. One longer GTM contract failed at 700 because OASIS/CAMEL truncated context and did not persist useful comments. The same contract passed at 1400.

Current recommendation:

```text
--max-tokens 1400 for full agent_decision_contract.json inputs
--max-tokens 700 is acceptable only for short direct questions
```

The script default was updated to 1400.

## Real-decision test set

### 1. Wait-window task

Input:

```text
runs/pilot_20260525_wait_window_task/agent_decision_contract.json
```

Core Simulation Layer recommendation:

```text
Counterfactual replay scaffolding
confidence: low (0.4848)
```

OASIS artifact:

```text
_tmp_camel_oasis_smoke/real_decision_runs_v2/wait_window_task/social_reaction_second_opinion.json
```

Observed result:

```json
{
  "status": "ok",
  "pass_gate": true,
  "agent_count": 6,
  "comment_count": 4,
  "action_count": 18,
  "elapsed_sec": 10.57
}
```

Added second-opinion signal:

- Strong pushback against shipping counterfactual replay before the first pilot outcome lands.
- Main concern: internal-process optimization before proof of user need.
- Trust concern: confidence is effectively coin-flip level.
- Recommended social/stakeholder adjustment: **pause or narrow**; ask pilot users what they actually want to replay after seeing first outcome.

Interpretation:

```text
Core says: counterfactual replay scaffolding is the best wait-window task.
OASIS says: do not ship it as a build task yet; validate demand for replay first.
```

This is useful because it changes the next action from “build scaffolding” to “validate whether replay is wanted.”

### 2. Next phase after sensitivity sliders

Input:

```text
runs/pilot_20260525_next_phase/agent_decision_contract.json
```

Core Simulation Layer recommendation:

```text
Polish slider and agent path
confidence: low (0.4848)
```

OASIS artifact:

```text
_tmp_camel_oasis_smoke/real_decision_runs_v2/next_phase/social_reaction_second_opinion.json
```

Observed result:

```json
{
  "status": "ok",
  "pass_gate": true,
  "agent_count": 6,
  "comment_count": 4,
  "action_count": 17,
  "elapsed_sec": 9.25
}
```

Added second-opinion signal:

- Strong pushback against polishing before real user behavior is observed.
- Main concern: polishing sliders may be a productive-looking delay tactic.
- Trust concern: the recommendation is built on simulation logic without enough external usage signal.
- Recommended social/stakeholder adjustment: **narrow**; put current sliders in front of 3-5 users and watch confusion/adoption before polishing.

Interpretation:

```text
Core says: polish slider and agent path.
OASIS says: expose current slider to users first; polish only after observed friction.
```

This is useful because it redirects effort from polish to direct behavioral validation.

### 3. Demo GTM motion

Input:

```text
_demo_gtm_out/agent_decision_contract.json
```

Core Simulation Layer recommendation:

```text
Founder-led Outbound
confidence: low (0.5568)
```

First rich-seed run at 700 tokens:

```json
{
  "status": "weak",
  "pass_gate": false,
  "comment_count": 0,
  "action_count": 13
}
```

Successful rerun at 1400 tokens:

```text
_tmp_camel_oasis_smoke/real_decision_runs_v2/demo_gtm_1400/social_reaction_second_opinion.json
```

```json
{
  "status": "ok",
  "pass_gate": true,
  "agent_count": 6,
  "comment_count": 5,
  "action_count": 17,
  "elapsed_sec": 16.21
}
```

Added second-opinion signal:

- Agreement that founder-led outbound is directionally reasonable.
- Pushback against a full 4-week / 40-email-per-week plan before a thinner test.
- Main concerns:
  - 5% reply-rate assumption is fragile.
  - cold email may be weak for some SEA/Cambodia operator contexts.
  - 40/week sustainability is less important than whether the pitch converts at all.
- Recommended social/stakeholder adjustment: **proceed but narrow**; run 10-20 highly personalized emails or 5 direct buyer conversations first.

Interpretation:

```text
Core says: founder-led outbound.
OASIS says: yes, but shrink it to the smallest manual evidence loop before scaling.
```

This is useful because it preserves the core direction while sharpening the validation step.

## Cross-run pattern

The second-opinion layer consistently added value when the core confidence was low:

1. It challenged build/polish work before user evidence.
2. It converted vague “validate assumption” language into concrete user-facing checks.
3. It exposed adoption/trust objections that the deterministic score did not express as strongly.
4. It did **not** produce a better ranking engine; it produced better friction/objection language.

That means OASIS should not become part of the core scoring engine.

It should remain a pressure-test layer for:

- low-confidence recommendations
- user-facing workflow changes
- GTM/adoption questions
- trust-sensitive Cambodia/social-commerce style decisions
- cases where stakeholder reaction matters more than deterministic scoring

## Product recommendation

Add a documented optional operator pattern, not core integration:

```bash
python scripts/oasis_second_opinion_smoke.py \
  --input runs/<run_id>/agent_decision_contract.json \
  --output-dir runs/<run_id>/oasis_second_opinion \
  --rounds 1 \
  --max-tokens 1400
```

Then compare:

```text
agent_decision_contract.json
social_reaction_second_opinion.json
```

The operator decision rule should be:

```text
If OASIS agrees with the direction but narrows the validation step, use the narrower validation step.
If OASIS raises real adoption/trust objections, add them to the operator brief.
If OASIS only repeats the core recommendation or emits generic advice, ignore it.
```

## Not recommended yet

Do not add any of these yet:

- default `simulation_layer run --with-oasis`
- required OASIS dependency in project install
- automatic score changes based on synthetic reactions
- Mission Control UI wiring
- multi-round agent-society runtime

## Next gate

The next useful slice is **not more OASIS complexity**.

It is a tiny comparison report generator:

```text
scripts/compare_oasis_second_opinion.py
```

Input:

```text
agent_decision_contract.json
social_reaction_second_opinion.json
```

Output:

```text
oasis_second_opinion_comparison.md
```

Purpose:

- summarize whether OASIS says proceed/narrow/pause/switch
- extract strongest objections
- extract smallest validation step
- state whether OASIS changed the operator next action

Only after that comparison report is useful on several real decisions should this become an optional CLI flag.
