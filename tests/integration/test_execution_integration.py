from pathlib import Path
import json
import shutil
import subprocess
import sys

from tests._paths import PROJECT_ROOT

from execution_integration.builder import build_execution_outcome_handoff, build_execution_proposal
from execution_integration.fixtures import (
    build_example_execution_outcome_handoff,
    build_example_execution_proposal,
    build_example_execution_run_state,
)
from execution_integration.json_schema import (
    build_execution_outcome_handoff_schema,
    build_execution_proposal_schema,
    build_execution_run_state_schema,
)
from simulation_layer.contracts import ObservedActorResponseSignal
from simulation_layer.examples.fixtures import (
    build_example_decision_change_review,
    build_example_mission_control_bundle,
)


def test_execution_proposal_builds_from_bundle_and_review() -> None:
    proposal = build_execution_proposal(
        build_example_mission_control_bundle(),
        approved_by="operator",
        approval_reason="Proceed with the recommended validation step.",
        destination_system="directive_kernel",
        decision_review=build_example_decision_change_review(),
        source_review_ref="artifacts/goldens/example_decision_change_review.json",
    )

    proposal.validate()
    assert proposal.simulation_id == "sim_branch_compare_001"
    assert proposal.execution_intent.validation_step_name
    assert proposal.execution_intent.destination_system == "directive_kernel"
    assert proposal.source_artifacts.decision_review_posture == "reconsider_favored_path"


def test_execution_proposal_schema_covers_core_fields() -> None:
    schema = build_execution_proposal_schema()

    assert schema["properties"]["status"]["enum"] == ["proposed", "approved_for_handoff", "handed_off"]
    assert "execution_intent" in schema["required"]
    assert "approval" in schema["required"]
    assert "source_artifacts" in schema["required"]


def test_execution_outcome_handoff_builds_observed_outcome_seed() -> None:
    proposal = build_example_execution_proposal().to_dict()

    handoff = build_execution_outcome_handoff(
        proposal,
        realized_score=6.4,
        evidence_strength=0.67,
        observed_upside=["Demand signal was clearer than expected."],
        observed_downside=["Review latency slowed follow-up."],
        observation_notes=["Outcome recorded after explicit operator review."],
        actor_response_signals=[
            ObservedActorResponseSignal(
                actor_id="actor_competitor_a",
                observed_response_kind="watch_and_wait",
                observed_timing="near_term",
                observed_intensity=4.2,
                notes=["Competitor visibility increased but no countermove landed yet."],
            )
        ],
        source_proposal_ref="artifacts/goldens/example_execution_proposal.json",
    )

    handoff.validate()
    assert handoff.execution_completion_status == "completed"
    assert handoff.observed_outcome_seed.actual_outcome_summary["realized_score"] == 6.4
    assert handoff.source_artifacts.source_proposal_ref == "artifacts/goldens/example_execution_proposal.json"


def test_execution_outcome_handoff_schema_covers_seed_and_source_fields() -> None:
    schema = build_execution_outcome_handoff_schema()

    assert schema["properties"]["outcome_status"]["enum"] == ["observed", "partial", "invalidated"]
    assert schema["properties"]["execution_completion_status"]["enum"] == ["completed", "partial", "cancelled"]
    assert "observed_outcome_seed" in schema["required"]
    assert "source_artifacts" in schema["required"]


def test_execution_run_state_tracks_proposal_and_outcome() -> None:
    run_state = build_example_execution_run_state()

    assert run_state["status"] == "outcome_recorded"
    assert "execution_outcome_handoff.json" in run_state["output_files"]


def test_example_execution_proposal_is_valid() -> None:
    proposal = build_example_execution_proposal()
    proposal.validate()
    payload = proposal.to_dict()

    assert payload["status"] == "approved_for_handoff"
    assert payload["execution_intent"]["execution_mode"] == "manual_handoff"
    assert payload["source_artifacts"]["source_bundle_ref"] == "artifacts/goldens/example_mission_control_bundle.json"


def test_example_execution_outcome_handoff_is_valid() -> None:
    handoff = build_example_execution_outcome_handoff()
    handoff.validate()
    payload = handoff.to_dict()

    assert payload["execution_completion_status"] == "completed"
    assert payload["observed_outcome_seed"]["outcome_status"] == "observed"
    assert payload["source_artifacts"]["source_proposal_ref"] == "artifacts/goldens/example_execution_proposal.json"


def test_execution_run_state_schema_covers_manifest_fields() -> None:
    schema = build_execution_run_state_schema()

    assert schema["properties"]["status"]["enum"] == ["approved_for_handoff", "outcome_recorded"]
    assert "output_files" in schema["required"]


def test_cli_writes_execution_proposal_and_schema() -> None:
    root = PROJECT_ROOT / ".tmp-test-execution-integration"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    bundle_path = root / "bundle.json"
    review_path = root / "review.json"
    proposal_path = root / "execution_proposal.json"
    outcome_dir = root / "outcome"
    schema_dir = root / "schemas"

    try:
        bundle_path.write_text(
            json.dumps(build_example_mission_control_bundle(), indent=2),
            encoding="utf-8",
        )
        review_path.write_text(
            json.dumps(build_example_decision_change_review(), indent=2),
            encoding="utf-8",
        )

        propose_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "execution_integration",
                "propose-execution",
                "--bundle",
                str(bundle_path),
                "--approved-by",
                "operator",
                "--approval-reason",
                "Approved for explicit handoff.",
                "--destination-system",
                "directive_kernel",
                "--decision-review",
                str(review_path),
                "--output",
                str(proposal_path),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert propose_cli.returncode == 0, propose_cli.stderr
        payload = json.loads(proposal_path.read_text(encoding="utf-8"))
        assert payload["execution_intent"]["destination_system"] == "directive_kernel"
        assert payload["approval"]["approved_by"] == "operator"

        outcome_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "execution_integration",
                "record-outcome",
                "--proposal",
                str(proposal_path),
                "--output-dir",
                str(outcome_dir),
                "--realized-score",
                "6.9",
                "--evidence-strength",
                "0.74",
                "--observed-upside",
                "Interviews produced a stronger repeated signal than expected.",
                "--observed-downside",
                "Review pacing delayed follow-up by one cycle.",
                "--observation-note",
                "Recorded after explicit operator review.",
                "--actor-signal-json",
                json.dumps(
                    {
                        "actor_id": "actor_partner_channel",
                        "observed_response_kind": "open_distribution",
                        "observed_timing": "near_term",
                        "observed_intensity": 5.5,
                        "notes": ["Partner requested a follow-up conversation."],
                    }
                ),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert outcome_cli.returncode == 0, outcome_cli.stderr
        handoff_payload = json.loads(
            (outcome_dir / "execution_outcome_handoff.json").read_text(encoding="utf-8")
        )
        seed_payload = json.loads((outcome_dir / "observed_outcome_seed.json").read_text(encoding="utf-8"))
        assert handoff_payload["destination_system"] == "directive_kernel"
        assert seed_payload["actual_outcome_summary"]["realized_score"] == 6.9
        run_state_payload = json.loads((outcome_dir / "execution_run_state.json").read_text(encoding="utf-8"))
        assert run_state_payload["status"] == "outcome_recorded"

        schema_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "execution_integration",
                "write-schemas",
                "--output-dir",
                str(schema_dir),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert schema_cli.returncode == 0, schema_cli.stderr
        assert (schema_dir / "execution_proposal.schema.json").exists()
        assert (schema_dir / "execution_outcome_handoff.schema.json").exists()
        assert (schema_dir / "execution_run_state.schema.json").exists()
    finally:
        if root.exists():
            shutil.rmtree(root)


def test_cli_write_example_accepts_output_dir() -> None:
    root = PROJECT_ROOT / ".tmp-test-execution-integration-example"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)

    try:
        example_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "execution_integration",
                "write-example",
                "--output-dir",
                str(root),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert example_cli.returncode == 0, example_cli.stderr
        proposal_path = root / "execution_proposal.json"
        assert proposal_path.exists()
        payload = json.loads(proposal_path.read_text(encoding="utf-8"))
        assert payload["status"] == "approved_for_handoff"
    finally:
        if root.exists():
            shutil.rmtree(root)
