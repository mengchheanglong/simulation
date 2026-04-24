from __future__ import annotations

import time

import pytest

import frontend_adapter.server as server
from simulation_layer.examples.fixtures import build_minimal_example_simulation_packet


def test_create_run_writes_primary_artifacts(tmp_path, monkeypatch):
    monkeypatch.setattr(server, "RUNS_ROOT", tmp_path / "runs")
    monkeypatch.setattr(server, "COMPARISONS_ROOT", tmp_path / "runs" / "_comparisons")

    packet = build_minimal_example_simulation_packet().to_dict()
    summary = server._create_run({"run_id": "smoke", "packet": packet, "with_calibration": True})

    assert summary["run_id"] == "smoke"
    state = {}
    for _ in range(200):
        state = server._load_json(server._state_path("smoke"))
        if state["status"] in {"completed", "failed"}:
            break
        time.sleep(0.05)

    assert state["status"] == "completed"
    assert (server._run_dir("smoke") / "operator_brief.json").exists()
    assert (server._run_dir("smoke") / "agent_decision_contract.json").exists()
    assert (server._run_dir("smoke") / "mission_control_bundle.json").exists()


def test_artifact_access_is_allowlisted(tmp_path, monkeypatch):
    monkeypatch.setattr(server, "RUNS_ROOT", tmp_path / "runs")
    run_dir = server._run_dir("safe")
    run_dir.mkdir(parents=True)

    with pytest.raises(ValueError):
        server._artifact_path("safe", "../README.md")

