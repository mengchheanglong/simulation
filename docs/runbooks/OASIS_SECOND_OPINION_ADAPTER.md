# OASIS Second-Opinion Adapter Runbook

## Purpose

Run a small external CAMEL/OASIS social-reaction simulation and write one machine-readable artifact:

```text
social_reaction_second_opinion.json
```

This remains **outside** the default Simulation Layer workflow. Use it only when stakeholder/social reaction is a real risk.

## Install sandbox

Use an isolated venv. Do not add OASIS/CAMEL to the core project dependencies yet.

```bash
mkdir -p _tmp_camel_oasis_smoke
cd _tmp_camel_oasis_smoke
uv venv --python 3.11 .venv
. .venv/Scripts/activate
uv pip install camel-oasis==0.2.5
```

## Run with a direct question

From repo root:

```bash
. _tmp_camel_oasis_smoke/.venv/Scripts/activate
python scripts/oasis_second_opinion_smoke.py \
  --question "Should we test path A or path B? React with support, objections, and smallest validation step." \
  --output-dir _tmp_camel_oasis_smoke/run_example \
  --rounds 1 \
  --max-tokens 700
```

For full `agent_decision_contract.json` inputs, prefer `--max-tokens 1400`; the script default is 1400 after the real-decision gate.

The script loads Hermes env files automatically when present:

- `~/AppData/Local/hermes/profiles/dev/.env`
- `~/AppData/Local/hermes/.env`

Current tested provider:

- `DEEPSEEK_API_KEY`
- CAMEL `ModelPlatformType.DEEPSEEK`
- CAMEL `ModelType.DEEPSEEK_CHAT`

## Run from a Simulation Layer artifact

```bash
python scripts/oasis_second_opinion_smoke.py \
  --input out/agent_decision_contract.json \
  --output-dir _tmp_camel_oasis_smoke/run_from_contract \
  --rounds 1 \
  --max-tokens 1400
```

`--max-tokens 1400` is recommended for full decision contracts. Short direct questions may use 700.

The script extracts likely fields such as `decision_question`, `question`, `goal`, `summary`, `recommended_path`, and `recommended_next_step`. For Simulation Layer `agent_decision_contract.json`, it extracts richer context: recommendation label, confidence, key reasons, assumptions, blockers, missing information, and recommended validation action.

## Stakeholder profiles

Default fixture:

```text
configs/oasis_second_opinion_stakeholders.json
```

Override it with:

```bash
--stakeholders path/to/stakeholders.json
```

The profile file should match OASIS Reddit profile format: `realname`, `username`, `bio`, `persona`, `age`, `gender`, `mbti`, `country`, `profession`, and `interested_topics`.

## Output contract

The output artifact includes:

```json
{
  "schema_version": "sim.external.oasis_second_opinion.1",
  "status": "ok",
  "pass_gate": true,
  "agent_count": 6,
  "action_count": 17,
  "comment_count": 5,
  "majority_signal": "...",
  "minority_signal": "...",
  "top_objections": [],
  "supporting_reactions": [],
  "limitations": []
}
```

Gate passes when the run produces non-empty comments and enough trace actions to prove actual agent activity.

## Verified run

Command class verified on this machine with the isolated venv.

Observed output:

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

Generated artifact:

```text
_tmp_camel_oasis_smoke/adapter_run2/social_reaction_second_opinion.json
```

Majority signal:

```text
Most reactions favored keeping the simulator optional/external rather than mandatory.
```

## Pitfalls

- Keep `--max-tokens` around 700 for short direct-question profile tests. Use 1400 for full `agent_decision_contract.json` inputs. Too small can produce technically successful but low-value runs, or weak runs where comments do not persist.
- Do not treat synthetic comments as prediction.
- Do not add OASIS/CAMEL to core dependencies until repeated runs show durable value.
- OASIS emits a SQLite DB and trace rows; the adapter summarizes them into a decision artifact.
- This is not a frontend or default workflow feature.
