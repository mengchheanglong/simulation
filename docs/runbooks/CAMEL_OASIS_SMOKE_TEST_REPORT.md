# CAMEL/OASIS Smoke Test Report

## Verdict

**OASIS passed a small usefulness smoke test. CAMEL works as the model/framework layer.**

Do **not** integrate them into every Simulation Layer run yet. The right next step is to treat OASIS as an **optional external second-opinion social-reaction simulator** that emits one artifact for agents to compare against the core Simulation Layer result.

## Test boundary

This was an external smoke test only.

- No `simulation_layer` source code was changed for integration.
- A temporary environment was created under `_tmp_camel_oasis_smoke`.
- The test used published packages:
  - `camel-oasis==0.2.5`
  - `camel-ai==0.2.78`
- Model provider used through CAMEL:
  - `ModelPlatformType.DEEPSEEK`
  - `ModelType.DEEPSEEK_CHAT`
- The available Hermes env provided `DEEPSEEK_API_KEY`; no OpenAI key was available in the shell.

## Install/import result

Command shape:

```bash
mkdir -p _tmp_camel_oasis_smoke
cd _tmp_camel_oasis_smoke
uv venv --python 3.11 .venv
. .venv/Scripts/activate
uv pip install camel-oasis==0.2.5
```

Result:

- install succeeded
- `import oasis` succeeded
- `import camel` succeeded
- OASIS exports included:
  - `ActionType`
  - `ManualAction`
  - `LLMAction`
  - `DefaultPlatformType`
  - `generate_reddit_agent_graph`
  - `make`

## CAMEL model result

CAMEL successfully called DeepSeek with OpenAI-style messages:

```python
from camel.models import ModelFactory
from camel.types import ModelPlatformType, ModelType

model = ModelFactory.create(
    model_platform=ModelPlatformType.DEEPSEEK,
    model_type=ModelType.DEEPSEEK_CHAT,
    model_config_dict={"temperature": 0, "max_tokens": 20},
)
resp = model.run([{"role": "user", "content": "Reply with exactly OK."}])
```

Observed response:

```text
OK.
```

## OASIS test profile

A custom 6-agent Reddit-style profile file was created:

- Cambodian social-commerce seller
- Cambodian cautious buyer
- startup/hackathon judge
- lean technical operator
- simulation researcher
- founder/operator

Seed question:

```text
Decision stress test. Our Simulation Layer is CLI/artifact-first. Should CAMEL/OASIS be integrated into every run, or kept as optional external second-opinion social-reaction testing only? Reply with objections or support based on your persona.
```

## Run 1 result

First run used too-small `max_tokens=160`.

Result:

- status: technically OK
- agents: 6
- post count: 1
- trace count: 14
- comments: 0
- likes/dislikes: 0

Conclusion: technically functional but **not useful**. Logs showed context/token truncation. This is an important tuning pitfall.

## Run 2 result

Second run used `max_tokens=700` and constrained actions to comment/like/dislike/do_nothing.

Observed result:

```json
{
  "status": "ok",
  "elapsed_sec": 9.63,
  "agent_count": 6,
  "post_count": 1,
  "comment_count": 5,
  "trace_count": 17
}
```

Persisted artifacts:

- `_tmp_camel_oasis_smoke/out2/oasis_smoke_reddit.db`
- `_tmp_camel_oasis_smoke/out2/oasis_smoke_result.json`
- `_tmp_camel_oasis_smoke/out2/oasis_smoke_summary.json`

## Useful signal produced

Majority synthetic stakeholder signal:

> Keep CAMEL/OASIS optional and external, not mandatory in every Simulation Layer run.

Minority signal:

> One buyer persona preferred automatic/default checks so optional tools are not forgotten.

Useful objections surfaced:

1. Mandatory integration increases dependency and maintenance overhead.
2. Mandatory simulation may imply false trust/prediction authority.
3. Use OASIS only when the decision has a social-reaction/stakeholder hypothesis.
4. If optional, the workflow needs a clear trigger so operators do not forget trust/safety checks.

## Assessment

Compared to the previous MiroFish CLI smoke test, direct OASIS is much more promising:

- MiroFish wrapper produced 0 agents and no verdict.
- Direct OASIS produced 6 agents, 5 comments, and inspectable SQLite traces.
- CAMEL can use DeepSeek on this machine.
- License is Apache 2.0, which is cleaner than adopting an AGPL wrapper.

But OASIS still has important caveats:

- It is dependency-heavy; install pulled large packages including Torch.
- It is not a decision engine by itself.
- Output is social-media-action oriented, not already a clean decision artifact.
- It needs a wrapper to convert DB traces/comments into a compact `social_reaction_second_opinion.json`.
- Small token budgets make it silently low-value.
- Synthetic reactions must not be treated as prediction.

## Recommendation

Proceed to a **second spike**, not full integration.

Recommended next spike:

```text
scripts/oasis_second_opinion_smoke.py
```

Input:

- one Simulation Layer packet or `agent_decision_contract.json`
- a small stakeholder profile JSON
- model config
- output directory

Output:

```text
social_reaction_second_opinion.json
```

Minimum output shape:

```json
{
  "status": "ok",
  "agent_count": 6,
  "action_count": 17,
  "comment_count": 5,
  "majority_signal": "...",
  "minority_signal": "...",
  "top_objections": [],
  "supporting_reactions": [],
  "workflow_recommendation": "...",
  "limitations": []
}
```

Gate for future integration:

- produces non-empty comments/reactions
- extracts objections into structured JSON
- takes less than ~30 seconds for 5-10 agents / one round
- does not require frontend or core workflow changes
- can run only when explicitly requested or when a decision has stakeholder/social reaction risk

## Adapter spike result

Implemented a standalone optional script:

```text
scripts/oasis_second_opinion_smoke.py
```

Added default stakeholder fixture:

```text
configs/oasis_second_opinion_stakeholders.json
```

Runbook:

```text
docs/runbooks/OASIS_SECOND_OPINION_ADAPTER.md
```

Verified command class:

```bash
python scripts/oasis_second_opinion_smoke.py \
  --question "Decision stress test. Should Simulation Layer add CAMEL/OASIS as an optional external second-opinion social-reaction artifact, or avoid it completely? React based on your persona with support, objections, and the smallest validation step." \
  --output-dir _tmp_camel_oasis_smoke/adapter_run2 \
  --rounds 1 \
  --max-tokens 700
```

Observed result:

```json
{
  "status": "ok",
  "pass_gate": true,
  "agent_count": 6,
  "comment_count": 5,
  "action_count": 17,
  "elapsed_sec": 7.64
}
```

Real-decision gate:

```text
docs/runbooks/OASIS_REAL_DECISION_GATE_REPORT.md
```

Summary: the adapter produced useful objections on 3 real `agent_decision_contract.json` inputs after richer seed extraction. Full contracts should use `--max-tokens 1400`; a longer GTM contract failed at 700 and passed at 1400.

Generated artifact:

```text
_tmp_camel_oasis_smoke/adapter_run2/social_reaction_second_opinion.json
```

Majority signal:

> Most reactions favored keeping the simulator optional/external rather than mandatory.

The adapter still remains external and opt-in. It is not wired into default `simulation_layer run` or `ask`.

## Decision

Current status: **promising external tool, not core dependency**.

Do not wire into the default Simulation Layer workflow yet. Use the standalone adapter for a few real decisions, then compare whether its social-reaction artifact changes any validation step or exposes objections the core brief missed.
