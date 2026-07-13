"""Thin file-based CLI for the Simulation Layer v0 prototype."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .calibration.analysis import build_calibration_history_view, build_calibration_report
from .calibration import (
    build_counterfactual_replay_corpus,
    build_pending_calibration_records,
    update_calibration_records,
)
from .contracts import SimulationPacket, SimulationResultPacket
from .scoring.engine import BranchComparisonEngine
from .examples.fixtures import (
    build_minimal_example_simulation_packet,
    write_default_decision_review_policy_artifact,
    build_example_simulation_packet,
    write_default_scoring_config_artifact,
    write_golden_fixture_artifacts,
)
from .outputs.run_history import build_run_history_view, build_run_lineage_index, load_run_lineage_index
from .io.json_schema import write_schema_artifacts
from .outputs.mission_control import (
    build_bundle_comparison_manifest,
    build_bundle_history_manifest,
    build_decision_change_review,
    build_decision_review_manifest,
    build_mission_control_bundle,
    build_mission_control_bundle_comparison,
    build_mission_control_history_view,
    build_mission_control_bundle_from_run_directory,
    load_mission_control_bundle,
)
from .outputs.decision_review_config import load_decision_review_policy
from .outputs.reports import (
    build_agent_decision_contract,
    build_calibration_follow_up_view,
    build_compact_result_report,
    build_decision_summary_view,
    build_operator_brief,
    build_risk_review_view,
    render_operator_brief_markdown,
    build_verbose_result_report,
)
from .scoring.config import load_scoring_config
from .io.serde import (
    load_calibration_records,
    load_observed_outcomes,
    load_simulation_packet,
    load_simulation_result,
    write_json,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Simulation Layer v0 CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    example = subparsers.add_parser("write-example", help="Write an example SimulationPacket JSON file")
    example.add_argument("--output", required=True, help="Path to write the example packet JSON")
    example.add_argument(
        "--mode",
        choices=("minimal", "full"),
        default="full",
        help="Packet template profile to write. Use minimal for the fastest authoring path.",
    )
    example.add_argument(
        "--include-external-actors",
        action="store_true",
        help="Include copied-state external actor projections in the example packet",
    )

    schemas = subparsers.add_parser("write-schemas", help="Write JSON Schema artifacts for v0 contracts")
    schemas.add_argument("--output-dir", required=True, help="Directory to write schema artifacts")

    goldens = subparsers.add_parser("write-goldens", help="Write checked-in style golden fixture artifacts")
    goldens.add_argument("--output-dir", required=True, help="Directory to write golden fixture artifacts")

    run = subparsers.add_parser("run", help="Evaluate a SimulationPacket JSON file")
    run.add_argument("--input", required=True, help="Path to the SimulationPacket JSON file")
    run.add_argument("--output-dir", required=True, help="Directory for result artifacts")
    run.add_argument("--scoring-config", help="Optional scoring config JSON file")
    run.add_argument(
        "--enable-external-actors",
        action="store_true",
        help="Enable bounded copied-state external actor preview logic",
    )
    run.add_argument(
        "--with-calibration",
        action="store_true",
        help="Also write pending CalibrationRecord artifacts",
    )

    scoring = subparsers.add_parser("write-scoring-config", help="Write the default branch scoring config JSON")
    scoring.add_argument("--output", required=True, help="Path to write the default scoring config JSON")

    decision_policy = subparsers.add_parser(
        "write-decision-review-policy",
        help="Write the default decision review policy config JSON",
    )
    decision_policy.add_argument("--output", required=True, help="Path to write the default decision review policy JSON")

    update = subparsers.add_parser("update-calibration", help="Apply observed outcomes to calibration records")
    update.add_argument("--records", required=True, help="Path to calibration_records.json")
    update.add_argument("--observed-outcomes", required=True, help="Path to observed outcomes JSON")
    update.add_argument("--output-dir", required=True, help="Directory for updated calibration artifacts")

    report = subparsers.add_parser("report-calibration", help="Build a calibration analysis report from updated records")
    report.add_argument("--records", required=True, help="Path to updated calibration records JSON")
    report.add_argument("--output-dir", required=True, help="Directory for calibration report artifacts")

    calibration_history = subparsers.add_parser(
        "build-calibration-history",
        help="Build a multi-run calibration learning history from calibration report files",
    )
    calibration_history.add_argument("--reports", nargs="+", required=True, help="One or more calibration report JSON files")
    calibration_history.add_argument("--output", required=True, help="Path to write the calibration history view JSON")

    index_run = subparsers.add_parser("index-run", help="Build a run lineage index from existing artifacts")
    index_run.add_argument("--packet", required=True, help="Path to simulation packet JSON")
    index_run.add_argument("--result", required=True, help="Path to simulation result JSON")
    index_run.add_argument("--output", required=True, help="Path to write the run lineage index JSON")
    index_run.add_argument("--calibration-records", help="Optional path to calibration records JSON")
    index_run.add_argument("--calibration-report", help="Optional path to calibration report JSON")

    history = subparsers.add_parser("build-history", help="Build a run history view from run lineage indexes")
    history.add_argument("--indexes", nargs="+", required=True, help="One or more run lineage index JSON files")
    history.add_argument("--output", required=True, help="Path to write the run history view JSON")

    bundle = subparsers.add_parser("bundle-run", help="Build a Mission Control bundle from a run directory")
    bundle.add_argument("--run-dir", required=True, help="Directory containing run artifacts")
    bundle.add_argument("--packet", required=True, help="Path to simulation packet JSON used for the run")
    bundle.add_argument("--output", required=True, help="Path to write the Mission Control bundle JSON")

    compare_bundles = subparsers.add_parser(
        "compare-bundles",
        help="Build a cross-run comparison artifact from Mission Control bundle files",
    )
    compare_bundles.add_argument("--bundles", nargs="+", required=True, help="Two or more Mission Control bundle JSON files")
    compare_bundles.add_argument("--output", required=True, help="Path to write the bundle comparison JSON")
    compare_bundles.add_argument("--baseline-simulation-id", help="Optional simulation_id to use as comparison baseline")

    bundle_history = subparsers.add_parser(
        "build-bundle-history",
        help="Build a Mission Control history view from Mission Control bundle files",
    )
    bundle_history.add_argument("--bundles", nargs="+", required=True, help="One or more Mission Control bundle JSON files")
    bundle_history.add_argument("--output", required=True, help="Path to write the Mission Control history view JSON")

    decision_review = subparsers.add_parser(
        "review-decision-change",
        help="Build a compact decision change review from Mission Control bundle files",
    )
    decision_review.add_argument("--bundles", nargs="+", required=True, help="Two or more Mission Control bundle JSON files")
    decision_review.add_argument("--output", required=True, help="Path to write the decision change review JSON")
    decision_review.add_argument("--baseline-simulation-id", help="Optional simulation_id to use as comparison baseline")
    decision_review.add_argument("--policy-config", help="Optional decision review policy JSON file")

    ask = subparsers.add_parser(
        "ask",
        help="Build and evaluate a SimulationPacket from a five-question input shape.",
    )
    ask.add_argument("decision_question", help="The decision question to evaluate.")
    ask.add_argument(
        "--candidates",
        required=True,
        nargs="+",
        metavar="NAME:ASSUMPTION",
        help="Two to five candidate paths. Each value has the form 'Name:core assumption'.",
    )
    ask.add_argument(
        "--framework",
        default="lean_validation",
        help="Named scoring framework. Defaults to lean_validation.",
    )
    ask.add_argument("--output-dir", required=True, help="Directory for run artifacts.")
    ask.add_argument("--time-horizon", default="30d", help="Time horizon, e.g. 30d, 90d.")
    ask.add_argument(
        "--success-criteria",
        nargs="*",
        default=None,
        help="Optional success criteria, repeated.",
    )
    ask.add_argument(
        "--constraints",
        nargs="*",
        default=None,
        help="Optional hard constraints, repeated.",
    )
    return parser


def cmd_write_example(output: str, include_external_actors: bool, mode: str) -> int:
    if mode == "minimal":
        packet = build_minimal_example_simulation_packet(include_external_actors=include_external_actors)
    else:
        packet = build_example_simulation_packet(include_external_actors=include_external_actors)
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    write_json(output_path, packet.to_dict())
    return 0


def _write_run_artifacts(
    packet: SimulationPacket,
    result: SimulationResultPacket,
    output_dir: str | Path,
    *,
    with_calibration: bool,
) -> Path:
    """Write all run artifacts to ``output_dir`` and return the resolved path.

    Writes the same files in the same order as ``cmd_run``: source packet,
    simulation result, operator brief (Markdown + JSON), agent decision contract, compact and
    verbose result reports, decision summary, risk review, summary alias of the
    compact report, optional pending calibration records, run lineage index,
    and the Mission Control bundle.
    """

    output_root = Path(output_dir)
    output_root.mkdir(parents=True, exist_ok=True)
    write_json(output_root / "packet.json", packet.to_dict())
    write_json(output_root / "simulation_result.json", result.to_dict())
    compact_report = build_compact_result_report(result)
    verbose_report = build_verbose_result_report(result)
    operator_brief = build_operator_brief(packet, result)
    agent_decision_contract = build_agent_decision_contract(packet, result)
    decision_summary = build_decision_summary_view(result)
    risk_review = build_risk_review_view(result)
    (output_root / "operator_brief.md").write_text(
        render_operator_brief_markdown(operator_brief),
        encoding="utf-8",
    )
    write_json(output_root / "operator_brief.json", operator_brief)
    write_json(output_root / "agent_decision_contract.json", agent_decision_contract)
    write_json(output_root / "compact_report.json", compact_report)
    write_json(output_root / "verbose_report.json", verbose_report)
    write_json(output_root / "decision_summary.json", decision_summary)
    write_json(output_root / "risk_review.json", risk_review)
    write_json(output_root / "summary.json", compact_report)
    run_lineage_index = build_run_lineage_index(packet, result)
    records = None

    if with_calibration:
        records = build_pending_calibration_records(result)
        write_json(output_root / "calibration_records.json", [record.to_dict() for record in records])
        run_lineage_index = build_run_lineage_index(packet, result, calibration_records=records)
    write_json(output_root / "run_lineage_index.json", run_lineage_index)
    write_json(
        output_root / "mission_control_bundle.json",
        build_mission_control_bundle(
            packet,
            result,
            calibration_records=records,
            primary_brief=operator_brief,
            compact_report=compact_report,
            decision_summary=decision_summary,
            risk_review=risk_review,
            run_lineage_index=run_lineage_index,
        ),
    )
    return output_root


def cmd_run(
    input_path: str,
    output_dir: str,
    with_calibration: bool,
    scoring_config_path: str | None,
    enable_external_actors: bool,
) -> int:
    packet = load_simulation_packet(input_path)
    config = load_scoring_config(scoring_config_path) if scoring_config_path else None
    result = BranchComparisonEngine(
        config=config,
        enable_external_actor_preview=enable_external_actors,
    ).evaluate(packet)

    _write_run_artifacts(packet, result, output_dir, with_calibration=with_calibration)
    return 0


def cmd_write_schemas(output_dir: str) -> int:
    write_schema_artifacts(output_dir)
    return 0


def cmd_write_goldens(output_dir: str) -> int:
    write_golden_fixture_artifacts(output_dir)
    return 0


def cmd_write_scoring_config(output: str) -> int:
    write_default_scoring_config_artifact(output)
    return 0


def cmd_write_decision_review_policy(output: str) -> int:
    write_default_decision_review_policy_artifact(output)
    return 0


def cmd_update_calibration(records_path: str, observed_outcomes_path: str, output_dir: str) -> int:
    records = load_calibration_records(records_path)
    observed_outcomes = load_observed_outcomes(observed_outcomes_path)
    updated_records = update_calibration_records(records, observed_outcomes)

    output_root = Path(output_dir)
    output_root.mkdir(parents=True, exist_ok=True)
    write_json(output_root / "updated_calibration_records.json", [record.to_dict() for record in updated_records])
    packet_path = output_root / "packet.json"
    result_path = output_root / "simulation_result.json"
    if packet_path.exists() and result_path.exists():
        packet = load_simulation_packet(packet_path)
        result = load_simulation_result(result_path)
        write_json(
            output_root / "counterfactual_replay_corpus.json",
            build_counterfactual_replay_corpus(
                packet,
                result,
                updated_records,
                observed_outcomes,
            ),
        )
    write_json(
        output_root / "calibration_summary.json",
        {
            "total_records": len(updated_records),
            "updated_records": len(observed_outcomes),
            "invalidated_scenarios": [
                record.scenario_id for record in updated_records if record.outcome_status == "invalidated"
            ],
        },
    )
    return 0


def cmd_report_calibration(records_path: str, output_dir: str) -> int:
    records = load_calibration_records(records_path)
    report = build_calibration_report(records)

    output_root = Path(output_dir)
    output_root.mkdir(parents=True, exist_ok=True)
    write_json(output_root / "calibration_report.json", report)
    write_json(output_root / "calibration_follow_up.json", build_calibration_follow_up_view(report))
    write_json(
        output_root / "report_summary.json",
        {
            "observed_records": report["observed_records"],
            "readiness_status": report["calibration_readiness"]["status"],
            "mean_absolute_score_error": report["metrics"]["mean_absolute_score_error"],
            "mean_absolute_evidence_gap": report["metrics"]["mean_absolute_evidence_gap"],
            "observed_actor_response_records": report["metrics"]["observed_actor_response_records"],
            "top_recurring_pattern": report["recurring_miss_patterns"][0] if report["recurring_miss_patterns"] else None,
        },
    )
    return 0


def cmd_build_calibration_history(report_paths: list[str], output_path: str) -> int:
    reports: list[dict[str, object]] = []
    for path in report_paths:
        report = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(report, dict):
            raise ValueError("Calibration report JSON document must be an object")
        reports.append(report)

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(output, build_calibration_history_view(reports))
    return 0


def cmd_index_run(
    packet_path: str,
    result_path: str,
    output_path: str,
    calibration_records_path: str | None,
    calibration_report_path: str | None,
) -> int:
    packet = load_simulation_packet(packet_path)
    result = load_simulation_result(result_path)
    calibration_records = (
        load_calibration_records(calibration_records_path) if calibration_records_path else None
    )
    calibration_report = None
    if calibration_report_path:
        calibration_report = json.loads(Path(calibration_report_path).read_text(encoding="utf-8"))
        if not isinstance(calibration_report, dict):
            raise ValueError("Calibration report JSON document must be an object")

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(
        output,
        build_run_lineage_index(
            packet,
            result,
            calibration_records=calibration_records,
            calibration_report=calibration_report,
        ),
    )
    return 0


def cmd_build_history(index_paths: list[str], output_path: str) -> int:
    indexes = [load_run_lineage_index(path) for path in index_paths]
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(output, build_run_history_view(indexes))
    return 0


def cmd_bundle_run(run_dir: str, packet_path: str, output_path: str) -> int:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(
        output,
        build_mission_control_bundle_from_run_directory(
            run_dir,
            packet_path=packet_path,
        ),
    )
    return 0


def cmd_compare_bundles(
    bundle_paths: list[str],
    output_path: str,
    baseline_simulation_id: str | None,
) -> int:
    bundles = [load_mission_control_bundle(path) for path in bundle_paths]
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    comparison = build_mission_control_bundle_comparison(
        bundles,
        baseline_simulation_id=baseline_simulation_id,
    )
    write_json(
        output,
        comparison,
    )
    write_json(
        output.with_name("bundle_comparison_manifest.json"),
        build_bundle_comparison_manifest(
            bundle_paths=[str(Path(path).resolve()) for path in bundle_paths],
            comparison_output_path=output,
            comparison=comparison,
            baseline_simulation_id=baseline_simulation_id,
        ),
    )
    return 0


def cmd_build_bundle_history(bundle_paths: list[str], output_path: str) -> int:
    bundles = [load_mission_control_bundle(path) for path in bundle_paths]
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    history = build_mission_control_history_view(bundles)
    write_json(output, history)
    write_json(
        output.with_name("bundle_history_manifest.json"),
        build_bundle_history_manifest(
            bundle_paths=[str(Path(path).resolve()) for path in bundle_paths],
            history_output_path=output,
            history=history,
        ),
    )
    return 0


def cmd_review_decision_change(
    bundle_paths: list[str],
    output_path: str,
    baseline_simulation_id: str | None,
    policy_config_path: str | None,
) -> int:
    bundles = [load_mission_control_bundle(path) for path in bundle_paths]
    policy = load_decision_review_policy(policy_config_path) if policy_config_path else None
    policy_source_ref = str(Path(policy_config_path).resolve()) if policy_config_path else None
    policy_source_kind = "file" if policy_config_path else "embedded_default"
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    review = build_decision_change_review(
        bundles,
        baseline_simulation_id=baseline_simulation_id,
        config=policy,
        policy_source_ref=policy_source_ref,
        policy_source_kind=policy_source_kind,
    )
    write_json(
        output,
        review,
    )
    write_json(
        output.with_name("decision_review_manifest.json"),
        build_decision_review_manifest(
            bundle_paths=[str(Path(path).resolve()) for path in bundle_paths],
            review_output_path=output,
            review=review,
            baseline_simulation_id=baseline_simulation_id,
        ),
    )
    return 0


def _parse_candidate_arg(value: str) -> tuple[str, str]:
    """Parse a single ``--candidates`` value of the form ``"Name:assumption"``.

    Splits on the first ``:`` and strips both halves. Raises
    :class:`argparse.ArgumentTypeError` (which argparse surfaces as a non-zero
    exit) when the value lacks a ``:`` separator or either half is empty
    after stripping.
    """

    if ":" not in value:
        raise argparse.ArgumentTypeError(
            f"Each --candidates value must be 'Name:assumption' (got: {value!r})."
        )
    raw_name, raw_assumption = value.split(":", 1)
    name = raw_name.strip()
    assumption = raw_assumption.strip()
    if not name or not assumption:
        raise argparse.ArgumentTypeError(
            f"Each --candidates value must be 'Name:assumption' (got: {value!r})."
        )
    return name, assumption


def cmd_ask(
    decision_question: str,
    candidates: list[str],
    framework: str,
    output_dir: str,
    time_horizon: str,
    success_criteria: list[str] | None,
    constraints: list[str] | None,
) -> int:
    from .examples.builders import simulate_decision

    parsed = [_parse_candidate_arg(item) for item in candidates]
    fqr = simulate_decision(
        decision_question=decision_question,
        time_horizon=time_horizon,
        candidates=parsed,
        success_criteria=success_criteria,
        constraints=constraints,
        framework=framework,
    )
    fqr.to_run_dir(output_dir)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "write-example":
        return cmd_write_example(args.output, args.include_external_actors, args.mode)
    if args.command == "write-schemas":
        return cmd_write_schemas(args.output_dir)
    if args.command == "write-goldens":
        return cmd_write_goldens(args.output_dir)
    if args.command == "write-scoring-config":
        return cmd_write_scoring_config(args.output)
    if args.command == "write-decision-review-policy":
        return cmd_write_decision_review_policy(args.output)
    if args.command == "update-calibration":
        return cmd_update_calibration(args.records, args.observed_outcomes, args.output_dir)
    if args.command == "report-calibration":
        return cmd_report_calibration(args.records, args.output_dir)
    if args.command == "build-calibration-history":
        return cmd_build_calibration_history(args.reports, args.output)
    if args.command == "index-run":
        return cmd_index_run(
            args.packet,
            args.result,
            args.output,
            args.calibration_records,
            args.calibration_report,
        )
    if args.command == "build-history":
        return cmd_build_history(args.indexes, args.output)
    if args.command == "bundle-run":
        return cmd_bundle_run(args.run_dir, args.packet, args.output)
    if args.command == "compare-bundles":
        return cmd_compare_bundles(
            args.bundles,
            args.output,
            args.baseline_simulation_id,
        )
    if args.command == "build-bundle-history":
        return cmd_build_bundle_history(args.bundles, args.output)
    if args.command == "review-decision-change":
        return cmd_review_decision_change(
            args.bundles,
            args.output,
            args.baseline_simulation_id,
            args.policy_config,
        )
    if args.command == "run":
        return cmd_run(
            args.input,
            args.output_dir,
            args.with_calibration,
            args.scoring_config,
            args.enable_external_actors,
        )
    if args.command == "ask":
        return cmd_ask(
            args.decision_question,
            args.candidates,
            args.framework,
            args.output_dir,
            args.time_horizon,
            args.success_criteria,
            args.constraints,
        )
    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
