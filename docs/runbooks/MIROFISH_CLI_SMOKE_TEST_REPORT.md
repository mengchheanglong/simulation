# MiroFish CLI Smoke Test Report

## Verdict

**Do not integrate or improve MiroFish CLI for this project yet.**

It did not pass the usefulness gate. The tested CLI fork became runnable only after temporary Windows/Codex subprocess fixes, but the bounded smoke simulation still failed before producing agents, report artifacts, or a verdict.

## Why this test was run

The project keeps MiroFish as reference material, but the desired workflow is CLI/artifact/agent-first decision support. MiroFish should only become an optional second-opinion simulator if it proves useful through a real smoke run.

## Test setup

- Repo under test: `https://github.com/amadad/mirofish-cli`
- Temporary checkout: `_tmp_mirofish_cli` under the Simulation Layer repo
- Provider: `LLM_PROVIDER=codex-cli`
- Available local binary: `codex`
- Seed file: `_tmp_mirofish_seed.md`
- Output directory: `_tmp_mirofish_runs`
- Run shape:

```bash
NO_COLOR=1 uv run mirofish run \
  --files C:/Users/User/projects/simulation/_tmp_mirofish_seed.md \
  --requirement "Simulate likely stakeholder/agent reaction and decide whether improving MiroFish CLI is worth doing for this workflow. Return structured objections, agreement/disagreement, and smallest validation step." \
  --platform parallel \
  --max-rounds 1 \
  --output-dir C:/Users/User/projects/simulation/_tmp_mirofish_runs \
  --json
```

## What worked

1. `uv sync` completed.
2. `uv run mirofish --help` worked.
3. After a temporary local doctor patch, `uv run mirofish doctor` passed.
4. After a temporary local LLM subprocess patch, `LLMClient('codex-cli').chat(...)` returned `OK`.
5. The smoke run reached ontology generation.

## Temporary patches required before the run could start

These were applied only to the temporary CLI checkout, not to Simulation Layer source:

1. Doctor checked for a `codex-cli` executable, but this Windows machine exposes Codex as the npm shim `codex.CMD`.
2. The LLM client called `["codex", ...]` directly from Python. On Windows this failed with `[WinError 2]` because `subprocess.run([...])` did not resolve the npm `.CMD` shim.
3. The LLM client used `cwd="/tmp"`, which is not a safe Windows cwd.

Temporary fix pattern:

```python
import shutil
import tempfile


def _resolve_cli_binary(name: str) -> str:
    return shutil.which(name) or name


def _safe_cwd() -> str:
    return tempfile.gettempdir()
```

Then call:

```python
[_resolve_cli_binary("codex"), "exec", "--skip-git-repo-check"]
```

## Failure evidence

The bounded run failed after ontology/graph/profile stages:

```text
[run_a95918a72515] ontology done — 10 entity types, 9 edge types
[run_a95918a72515] graph done — 0 nodes, 0 edges
[run_a95918a72515] profiles done — 0 agents
[run_a95918a72515] simulation FAILED: Simulation is not ready, current status: failed. Please call the /prepare endpoint first
```

`mirofish runs status run_a95918a72515 --json` reported:

```json
{
  "run_id": "run_a95918a72515",
  "status": "failed",
  "report_id": null,
  "task_message": "Simulation is not ready, current status: failed. Please call the /prepare endpoint first",
  "error": "Simulation is not ready, current status: failed. Please call the /prepare endpoint first"
}
```

Only input/ontology artifacts were written. No `report/verdict.json`, no useful `report/quality.json`, no `simulation/actions.jsonl`, and no stakeholder interaction evidence were produced.

## Gate result

Failed.

MiroFish CLI is not currently useful enough for this repo's default workflow because the smoke run produced:

- 0 graph nodes
- 0 graph edges
- 0 agents
- no simulation actions
- no report
- no verdict
- no second-opinion signal

## Decision

Treat MiroFish as reference material only.

Do not:

- integrate it into `simulation_layer`
- build a MiroFish adapter
- add MiroFish as a dependency
- spend project time improving it

until a future smoke test produces structured artifacts worth consuming.

## Future retest gate

Only reconsider MiroFish if a future run produces at minimum:

- `report/verdict.json`
- `report/quality.json`
- `simulation/actions.jsonl`
- nonzero agent count
- nonzero action count beyond setup
- a clear second-opinion disagreement, objection, or stakeholder signal

Even if it passes later, keep it external and artifact-based. Do not vendor AGPL source into the core project without deliberate license review.
