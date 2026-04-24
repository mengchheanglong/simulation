"""Local HTTP adapter for the standalone Simulation Layer frontend.

This adapter is intentionally thin: it serves static frontend files, writes
packet JSON, launches the existing Simulation Layer flow, and reads generated
artifacts. It does not implement scoring, orchestration, or live execution.
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import re
import threading
import traceback
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

from simulation_layer.cli import (
    cmd_build_bundle_history,
    cmd_compare_bundles,
    cmd_report_calibration,
    cmd_run,
    cmd_update_calibration,
)
from simulation_layer.examples.fixtures import build_minimal_example_simulation_packet
from simulation_layer.io.serde import write_json


REPO_ROOT = Path(__file__).resolve().parents[1]
FRONTEND_SOURCE_ROOT = REPO_ROOT / "frontend"
FRONTEND_BUILD_ROOT = FRONTEND_SOURCE_ROOT / "dist"
RUNS_ROOT = REPO_ROOT / "runs"
COMPARISONS_ROOT = RUNS_ROOT / "_comparisons"
RUN_ID_RE = re.compile(r"^[A-Za-z0-9_.-]+$")

ARTIFACT_ALLOWLIST = {
    "agent_decision_contract.json",
    "calibration_follow_up.json",
    "calibration_records.json",
    "calibration_report.json",
    "compact_report.json",
    "decision_summary.json",
    "mission_control_bundle.json",
    "operator_brief.json",
    "operator_brief.md",
    "packet.json",
    "risk_review.json",
    "run_lineage_index.json",
    "simulation_result.json",
    "updated_calibration_records.json",
    "verbose_report.json",
}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _json_response(handler: BaseHTTPRequestHandler, status: int, payload: Any) -> None:
    body = json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def _text_response(handler: BaseHTTPRequestHandler, status: int, payload: str, content_type: str) -> None:
    body = payload.encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", f"{content_type}; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def _read_json_body(handler: BaseHTTPRequestHandler) -> dict[str, Any]:
    length = int(handler.headers.get("Content-Length", "0"))
    if length == 0:
        return {}
    raw = handler.rfile.read(length)
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("JSON body must be an object")
    return data


def _safe_run_id(run_id: str) -> str:
    if not RUN_ID_RE.match(run_id):
        raise ValueError("run_id may only contain letters, numbers, underscore, hyphen, and dot")
    return run_id


def _run_dir(run_id: str) -> Path:
    return RUNS_ROOT / _safe_run_id(run_id)


def _state_path(run_id: str) -> Path:
    return _run_dir(run_id) / "run_state.json"


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _frontend_root() -> Path:
    return FRONTEND_BUILD_ROOT if (FRONTEND_BUILD_ROOT / "index.html").exists() else FRONTEND_SOURCE_ROOT


def _missing_frontend_build_html() -> str:
    return """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Simulation Layer Frontend</title>
    <style>
      body { margin: 0; min-height: 100vh; display: grid; place-items: center; font-family: Segoe UI, sans-serif; background: #f5f1e8; color: #0d0e0f; }
      main { max-width: 760px; margin: 32px; padding: 32px; background: #fffef8; border: 3px solid #0d0e0f; border-radius: 22px; box-shadow: 8px 8px 0 #0d0e0f; }
      h1 { margin-top: 0; font-size: clamp(2rem, 5vw, 4rem); line-height: .95; letter-spacing: -.06em; }
      code { display: block; padding: 12px; background: #111315; color: #f5f1e8; border-radius: 12px; }
    </style>
  </head>
  <body>
    <main>
      <h1>Frontend build not found.</h1>
      <p>The local API adapter is running. For development, start the Vue/Vite frontend separately:</p>
      <code>cd frontend<br />npm install<br />npm run dev</code>
      <p>Then open http://127.0.0.1:3000. For adapter-served production use, run <strong>npm run build</strong> first.</p>
    </main>
  </body>
</html>"""


def _write_state(run_id: str, **updates: Any) -> dict[str, Any]:
    run_dir = _run_dir(run_id)
    run_dir.mkdir(parents=True, exist_ok=True)
    path = _state_path(run_id)
    state = _load_json(path) if path.exists() else {"run_id": run_id, "created_at": _now()}
    state.update(updates)
    state["updated_at"] = _now()
    temp_path = path.with_name(f"{path.name}.tmp")
    temp_path.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
    temp_path.replace(path)
    return state


def _artifact_path(run_id: str, artifact_name: str) -> Path:
    if artifact_name not in ARTIFACT_ALLOWLIST:
        raise ValueError(f"Unsupported artifact: {artifact_name}")
    path = _run_dir(run_id) / artifact_name
    if not path.exists():
        raise FileNotFoundError(artifact_name)
    return path


def _run_summary(run_id: str) -> dict[str, Any]:
    state_path = _state_path(run_id)
    state = _load_json(state_path) if state_path.exists() else {"run_id": run_id, "status": "unknown"}
    summary: dict[str, Any] = {
        "run_id": run_id,
        "status": state.get("status", "unknown"),
        "created_at": state.get("created_at"),
        "updated_at": state.get("updated_at"),
        "error": state.get("error"),
        "has_operator_brief": (_run_dir(run_id) / "operator_brief.json").exists(),
        "has_calibration_follow_up": (_run_dir(run_id) / "calibration_follow_up.json").exists(),
    }
    brief_path = _run_dir(run_id) / "operator_brief.json"
    if brief_path.exists():
        brief = _load_json(brief_path).get("brief", {})
        summary.update(
            {
                "simulation_id": _load_json(brief_path).get("simulation_id"),
                "decision_question": brief.get("decision_question"),
                "recommended_path_label": brief.get("recommended_path_label"),
                "confidence_label": brief.get("confidence_label"),
                "overall_confidence": brief.get("overall_confidence"),
            }
        )
    return summary


def _list_runs() -> list[dict[str, Any]]:
    RUNS_ROOT.mkdir(parents=True, exist_ok=True)
    run_ids = [
        item.name
        for item in RUNS_ROOT.iterdir()
        if item.is_dir() and not item.name.startswith("_") and RUN_ID_RE.match(item.name)
    ]
    summaries = [_run_summary(run_id) for run_id in run_ids]
    return sorted(summaries, key=lambda item: str(item.get("created_at") or ""), reverse=True)


def _run_simulation_background(
    run_id: str,
    *,
    with_calibration: bool,
    enable_external_actors: bool,
    scoring_config: str | None,
) -> None:
    run_dir = _run_dir(run_id)
    try:
        _write_state(run_id, status="running", started_at=_now(), error=None)
        cmd_run(
            str(run_dir / "packet.json"),
            str(run_dir),
            with_calibration,
            scoring_config,
            enable_external_actors,
        )
        _write_state(run_id, status="completed", completed_at=_now(), error=None)
    except Exception as exc:  # pragma: no cover - surfaced through run_state.json
        _write_state(
            run_id,
            status="failed",
            failed_at=_now(),
            error=str(exc),
            traceback=traceback.format_exc(),
        )


def _create_run(payload: dict[str, Any]) -> dict[str, Any]:
    packet = payload.get("packet")
    if packet is None:
        packet = build_minimal_example_simulation_packet().to_dict()
    if not isinstance(packet, dict):
        raise ValueError("packet must be an object")

    requested_id = payload.get("run_id")
    if requested_id is None:
        requested_id = f"run_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
    run_id = _safe_run_id(str(requested_id))
    run_dir = _run_dir(run_id)
    if run_dir.exists() and any(run_dir.iterdir()):
        raise FileExistsError(f"Run already exists: {run_id}")

    run_dir.mkdir(parents=True, exist_ok=True)
    write_json(run_dir / "packet.json", packet)
    _write_state(
        run_id,
        status="queued",
        packet_path=str((run_dir / "packet.json").resolve()),
        output_dir=str(run_dir.resolve()),
        with_calibration=bool(payload.get("with_calibration", True)),
        enable_external_actors=bool(payload.get("enable_external_actors", False)),
    )

    thread = threading.Thread(
        target=_run_simulation_background,
        kwargs={
            "run_id": run_id,
            "with_calibration": bool(payload.get("with_calibration", True)),
            "enable_external_actors": bool(payload.get("enable_external_actors", False)),
            "scoring_config": payload.get("scoring_config"),
        },
        daemon=True,
    )
    thread.start()
    return _run_summary(run_id)


def _record_observed_outcomes(run_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    outcomes = payload.get("observed_outcomes")
    if not isinstance(outcomes, list):
        raise ValueError("observed_outcomes must be an array")
    run_dir = _run_dir(run_id)
    if not (run_dir / "calibration_records.json").exists():
        raise FileNotFoundError("calibration_records.json")
    observed_path = run_dir / "observed_outcomes.json"
    write_json(observed_path, outcomes)
    _write_state(run_id, status="calibrating")
    cmd_update_calibration(
        str(run_dir / "calibration_records.json"),
        str(observed_path),
        str(run_dir),
    )
    cmd_report_calibration(str(run_dir / "updated_calibration_records.json"), str(run_dir))
    _write_state(run_id, status="completed", calibration_updated_at=_now())
    return {
        "run": _run_summary(run_id),
        "calibration_follow_up": _load_json(run_dir / "calibration_follow_up.json"),
    }


def _build_history(payload: dict[str, Any]) -> dict[str, Any]:
    run_ids = payload.get("run_ids")
    if not isinstance(run_ids, list) or not run_ids:
        raise ValueError("run_ids must be a non-empty array")
    bundle_paths = [str(_artifact_path(str(run_id), "mission_control_bundle.json")) for run_id in run_ids]
    output_path = COMPARISONS_ROOT / "mission_control_history_view.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cmd_build_bundle_history(bundle_paths, str(output_path))
    return _load_json(output_path)


def _compare_runs(payload: dict[str, Any]) -> dict[str, Any]:
    run_ids = payload.get("run_ids")
    if not isinstance(run_ids, list) or len(run_ids) < 2:
        raise ValueError("run_ids must contain at least two runs")
    bundle_paths = [str(_artifact_path(str(run_id), "mission_control_bundle.json")) for run_id in run_ids]
    output_path = COMPARISONS_ROOT / "mission_control_bundle_comparison.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cmd_compare_bundles(bundle_paths, str(output_path), payload.get("baseline_simulation_id"))
    return _load_json(output_path)


class FrontendAdapterHandler(BaseHTTPRequestHandler):
    server_version = "SimulationFrontendAdapter/0.1"

    def log_message(self, format: str, *args: Any) -> None:
        print(f"[frontend-adapter] {self.address_string()} - {format % args}")

    def do_GET(self) -> None:
        try:
            parsed = urlparse(self.path)
            path = unquote(parsed.path)
            if path == "/api/health":
                _json_response(self, HTTPStatus.OK, {"status": "ok", "repo_root": str(REPO_ROOT)})
                return
            if path == "/api/runs":
                _json_response(self, HTTPStatus.OK, {"runs": _list_runs()})
                return
            if path.startswith("/api/runs/"):
                self._handle_run_get(path)
                return
            self._serve_static(path)
        except FileNotFoundError as exc:
            _json_response(self, HTTPStatus.NOT_FOUND, {"error": str(exc)})
        except Exception as exc:
            _json_response(self, HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})

    def do_POST(self) -> None:
        try:
            parsed = urlparse(self.path)
            path = unquote(parsed.path)
            payload = _read_json_body(self)
            if path == "/api/packet-templates/minimal":
                _json_response(self, HTTPStatus.OK, build_minimal_example_simulation_packet().to_dict())
                return
            if path == "/api/runs":
                _json_response(self, HTTPStatus.CREATED, _create_run(payload))
                return
            if path == "/api/history/build":
                _json_response(self, HTTPStatus.OK, _build_history(payload))
                return
            if path == "/api/compare":
                _json_response(self, HTTPStatus.OK, _compare_runs(payload))
                return
            if path.startswith("/api/runs/") and path.endswith("/observed-outcomes"):
                parts = path.strip("/").split("/")
                _json_response(self, HTTPStatus.OK, _record_observed_outcomes(parts[2], payload))
                return
            _json_response(self, HTTPStatus.NOT_FOUND, {"error": f"Unknown endpoint: {path}"})
        except FileExistsError as exc:
            _json_response(self, HTTPStatus.CONFLICT, {"error": str(exc)})
        except FileNotFoundError as exc:
            _json_response(self, HTTPStatus.NOT_FOUND, {"error": str(exc)})
        except Exception as exc:
            _json_response(self, HTTPStatus.BAD_REQUEST, {"error": str(exc)})

    def _handle_run_get(self, path: str) -> None:
        parts = path.strip("/").split("/")
        if len(parts) == 3 and parts[0] == "api" and parts[1] == "runs":
            _json_response(self, HTTPStatus.OK, _run_summary(parts[2]))
            return
        if len(parts) == 4 and parts[3] == "status":
            state_path = _state_path(parts[2])
            if not state_path.exists():
                raise FileNotFoundError("run_state.json")
            _json_response(self, HTTPStatus.OK, _load_json(state_path))
            return
        if len(parts) == 5 and parts[3] == "artifacts":
            artifact = _artifact_path(parts[2], parts[4])
            if artifact.suffix == ".md":
                _text_response(self, HTTPStatus.OK, artifact.read_text(encoding="utf-8"), "text/markdown")
            else:
                _json_response(self, HTTPStatus.OK, _load_json(artifact))
            return
        _json_response(self, HTTPStatus.NOT_FOUND, {"error": f"Unknown endpoint: {path}"})

    def _serve_static(self, path: str) -> None:
        if not (FRONTEND_BUILD_ROOT / "index.html").exists():
            _text_response(self, HTTPStatus.OK, _missing_frontend_build_html(), "text/html")
            return
        frontend_root = _frontend_root()
        static_path = frontend_root / "index.html" if path in {"", "/"} else frontend_root / path.lstrip("/")
        resolved = static_path.resolve()
        if not str(resolved).startswith(str(frontend_root.resolve())) or not resolved.exists():
            resolved = frontend_root / "index.html"
        content_type = mimetypes.guess_type(str(resolved))[0] or "application/octet-stream"
        body = resolved.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Serve the local Simulation Layer frontend")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args(argv)

    RUNS_ROOT.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer((args.host, args.port), FrontendAdapterHandler)
    print(f"Serving Simulation Layer frontend at http://{args.host}:{args.port}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping frontend adapter.")
    finally:
        server.server_close()
    return 0
