# Gate A Practice Materials

These materials help the **operator** prepare for Gate A. They are **not** given to the first-time user during a scored Gate A attempt.

## Gate A pass rule (unchanged)

A scored Gate A attempt must:

1. Use a first-time user (not the author)
2. Give **only** the README five-minute path (no coaching)
3. Produce a usable brief in under five minutes
4. Record timing in `docs/runbooks/PHASE_1_EXIT_GATE_REPORT.md`

If the user is coached, or given extra packets/templates beyond README, the attempt may still teach something, but it **does not** count as Gate A pass.

## Practice pack (operator only)

Filled example run:

- `docs/examples/filled_gate_a_practice_packet/`

Useful files inside:

- `packet.json` — example of a valid minimal decision packet
- `operator_brief.md` — example of the human-facing output
- `agent_decision_contract.json` — example of the machine-facing output

Operator dry-run:

```powershell
python -m simulation_layer ask "Which validation experiment should we run next?" `
  --candidates "Interviews:buyers will talk" "Waitlist:signups prove demand" `
  --output-dir out_gate_a_dry_run
```

Then open `out_gate_a_dry_run/operator_brief.md`.

## Suggested Gate A script (when a volunteer is available)

1. Start timer.
2. Point the user at `README.md` only.
3. Ask them to run a real decision of their own with the five-minute path.
4. Stop when they have opened `operator_brief.md` or five minutes elapse.
5. Record result in `PHASE_1_EXIT_GATE_REPORT.md`.
