# Standalone Frontend Runbook

This runbook describes the local standalone frontend for the Simulation Layer.

The frontend is an operator-first surface over the existing file-based Simulation Layer artifacts. It does not replace the CLI, scoring engine, packet contracts, or Mission Control bundle surface.

## Boundary

The frontend may:

- generate a minimal packet template
- save a packet into a local run directory
- launch the existing Simulation Layer run flow
- read generated artifacts
- submit observed outcomes for calibration
- build history and comparison views from existing bundle artifacts

The frontend must not:

- mutate live Directive Kernel state
- launch real execution
- act as Mission Control
- run world-runtime flows by default
- add hidden autonomy or background decision loops

## MiroFish Reference Use

The frontend borrows bounded presentation patterns from `references/MiroFish`:

- Vue 3 + Vite frontend structure
- Vue Router route framing
- axios-based local API client
- staged workflow framing
- compact status cards
- report/workbench split layout
- local monitor/log style for long-running work
- high-contrast bordered dashboard styling

The frontend intentionally does not borrow:

- graph-first product identity
- social-agent timelines
- chat or agent-interview surfaces
- world runtime controls
- prediction-theater framing
- MiroFish product naming, identity, or default operator story

The Simulation Layer frontend remains a decision-support dashboard over existing artifacts.

## Start The Frontend For Development

The frontend now uses the same framework family as MiroFish: Vue 3 + Vite.

Start the local Python adapter from the repo root:

```powershell
python -m frontend_adapter --host 127.0.0.1 --port 8765
```

Then start the Vite frontend in another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open:

```text
http://127.0.0.1:3000
```

Vite proxies `/api` to the local adapter on port `8765`.

## Serve A Built Frontend

For adapter-served use without the Vite dev server:

```powershell
cd frontend
npm install
npm run build
cd ..
python -m frontend_adapter --host 127.0.0.1 --port 8765
```

Then open:

```text
http://127.0.0.1:8765
```

If `frontend/dist/index.html` is missing, the adapter serves an instruction page instead of attempting to run unbuilt Vue source.

## Canonical Operator Flow

1. Open the frontend home page.
2. Select `New Run`.
3. Edit the guided minimal packet fields.
4. Select `Update JSON` if you changed guided fields.
5. Select `Launch Run`.
6. Wait for the run status page to complete.
7. Read the `Brief` tab first.
8. Use `Analysis`, `Calibration`, and `Bundle` only as drilldowns.
9. Use `History` only after multiple completed runs exist.

## Local File Layout

The adapter writes local run artifacts under:

```text
runs/<run_id>/
```

Each run directory contains:

- `packet.json`
- `run_state.json`
- the normal Simulation Layer run artifacts such as `operator_brief.json`, `decision_summary.json`, `risk_review.json`, and `mission_control_bundle.json`
- calibration artifacts after observed outcomes are submitted

Generated cross-run comparison artifacts are written under:

```text
runs/_comparisons/
```

## API Surface

The adapter intentionally exposes a small local API:

- `GET /api/health`
- `POST /api/packet-templates/minimal`
- `POST /api/runs`
- `GET /api/runs`
- `GET /api/runs/:runId`
- `GET /api/runs/:runId/status`
- `GET /api/runs/:runId/artifacts/:artifactName`
- `POST /api/runs/:runId/observed-outcomes`
- `POST /api/history/build`
- `POST /api/compare`

The artifact endpoint is allowlisted. It is not a general local file browser.

## Implementation Notes

The adapter calls existing Simulation Layer functions that are already used by the CLI. It should remain a wrapper, not a second simulation implementation.

The frontend is a Vue/Vite app. Its API client only talks to the thin local adapter, and the adapter only reads/writes allowlisted local artifacts and invokes existing Simulation Layer CLI-backed functions.

## Validation

Run these checks after changes:

```powershell
python -m py_compile frontend_adapter\server.py frontend_adapter\__main__.py
node --check frontend\src\main.js frontend\src\api\index.js frontend\src\router\index.js frontend\vite.config.js
pytest -q
```

If Node dependencies are installed, also run:

```powershell
cd frontend
npm run build
```
