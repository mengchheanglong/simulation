"""Run a tiny CAMEL/OASIS social-reaction second-opinion smoke test.

This script is intentionally standalone. It does not wire OASIS into the default
Simulation Layer workflow; it only proves whether an optional external run can
produce a compact artifact worth comparing against `agent_decision_contract.json`.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sqlite3
import time
import traceback
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_STAKEHOLDERS = REPO_ROOT / "configs" / "oasis_second_opinion_stakeholders.json"
DEFAULT_SEED = (
    "Decision stress test. Our Simulation Layer is CLI/artifact-first. "
    "Should CAMEL/OASIS be integrated into every run, or kept as optional "
    "external second-opinion social-reaction testing only? Reply with objections "
    "or support based on your persona."
)


def _load_env_file(path: Path) -> None:
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def _load_default_env() -> None:
    candidates = [
        Path.home() / "AppData" / "Local" / "hermes" / "profiles" / "dev" / ".env",
        Path.home() / "AppData" / "Local" / "hermes" / ".env",
    ]
    for path in candidates:
        _load_env_file(path)


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _find_first(data: Any, keys: tuple[str, ...]) -> str | None:
    if isinstance(data, dict):
        for key in keys:
            value = data.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
        for value in data.values():
            found = _find_first(value, keys)
            if found:
                return found
    elif isinstance(data, list):
        for item in data:
            found = _find_first(item, keys)
            if found:
                return found
    return None


def seed_from_input(input_path: Path | None, question: str | None) -> str:
    if question:
        return question.strip()
    if not input_path:
        return DEFAULT_SEED
    data = _read_json(input_path)

    if isinstance(data, dict) and str(data.get("schema_version", "")).startswith("sim.v0.agent_decision_contract"):
        decision_data = data.get("decision", {}) if isinstance(data.get("decision"), dict) else {}
        next_action = data.get("recommended_next_action", {}) if isinstance(data.get("recommended_next_action"), dict) else {}
        assumptions = data.get("top_assumptions", []) if isinstance(data.get("top_assumptions"), list) else []
        blockers = data.get("decision_blockers", []) if isinstance(data.get("decision_blockers"), list) else []
        missing = data.get("missing_information", []) if isinstance(data.get("missing_information"), list) else []

        assumption_lines = []
        for item in assumptions[:3]:
            if isinstance(item, dict):
                statement = item.get("statement")
                confidence = item.get("confidence")
                sensitivity = item.get("sensitivity")
                if statement:
                    assumption_lines.append(f"- {statement} (confidence={confidence}, sensitivity={sensitivity})")

        blocker_lines = []
        seen_blockers: set[str] = set()
        for item in blockers:
            if len(blocker_lines) >= 3:
                break
            if isinstance(item, dict):
                trigger = item.get("trigger") or item.get("step_label")
                adjustment = item.get("recommended_adjustment")
                dedupe_key = str(trigger)
                if trigger and dedupe_key not in seen_blockers:
                    seen_blockers.add(dedupe_key)
                    blocker_lines.append(f"- {trigger}" + (f" Adjustment: {adjustment}" if adjustment else ""))

        parts = [
            "Social-reaction second-opinion request for a Simulation Layer decision.",
            f"Decision question: {decision_data.get('question')}",
            f"Current recommendation: {decision_data.get('recommended_path_label') or decision_data.get('recommended_path')}",
            f"Confidence: {decision_data.get('confidence_label')} ({decision_data.get('overall_confidence')})",
            "Core reasons: " + "; ".join(str(x) for x in data.get("key_reasons", [])[:3]),
            "Top assumptions:\n" + "\n".join(assumption_lines) if assumption_lines else None,
            "Decision blockers / fragile points:\n" + "\n".join(blocker_lines) if blocker_lines else None,
            "Missing information: " + "; ".join(str(x) for x in missing[:3]) if missing else None,
            f"Recommended next validation action: {next_action.get('name')} — {next_action.get('description')} Why: {next_action.get('why_this_next')}",
            "React based on your persona. Name support, objections, trust issues, adoption friction, and the smallest real-world validation step. Also say whether the recommendation should proceed, narrow, pause, or switch.",
        ]
        return "\n".join(p for p in parts if p and "None" not in p)

    decision = _find_first(data, ("decision_question", "question", "goal", "summary"))
    recommendation = _find_first(data, ("recommended_path", "recommendation", "recommended_next_step", "next_action"))
    blockers = _find_first(data, ("decision_blockers", "missing_information", "top_assumption", "fragile_assumption"))
    parts = [
        "Social-reaction second-opinion request for a Simulation Layer decision.",
        f"Decision: {decision}" if decision else None,
        f"Current recommendation: {recommendation}" if recommendation else None,
        f"Known blocker/fragile point: {blockers}" if blockers else None,
        "React based on your persona. Name support, objections, trust issues, adoption friction, and the smallest real-world validation step.",
    ]
    return " ".join(p for p in parts if p)


def table_rows(db_path: Path, table: str, limit: int = 100) -> list[dict[str, Any]]:
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    try:
        return [dict(row) for row in con.execute(f"select * from {table} limit ?", (limit,)).fetchall()]
    finally:
        con.close()


def table_count(db_path: Path, table: str) -> int:
    con = sqlite3.connect(db_path)
    try:
        return int(con.execute(f"select count(*) from {table}").fetchone()[0])
    except sqlite3.Error:
        return 0
    finally:
        con.close()


def sentence_candidates(text: str) -> list[str]:
    parts: list[str] = []
    for chunk in text.replace("!", ".").replace("?", ".").split("."):
        clean = chunk.strip()
        if len(clean) >= 30:
            parts.append(clean)
    return parts


def analyze_reactions(comments: list[dict[str, Any]]) -> dict[str, Any]:
    texts = [str(c.get("content", "")).strip() for c in comments if str(c.get("content", "")).strip()]
    optional_words = ("optional", "external", "opt-in", "on demand", "separate")
    mandatory_words = ("every run", "mandatory", "built-in", "integrate it", "automatic", "default")
    optional_count = sum(any(w in t.lower() for w in optional_words) for t in texts)
    mandatory_count = sum(any(w in t.lower() for w in mandatory_words) for t in texts)

    objection_terms = ("risk", "objection", "worr", "overbuild", "complex", "bloat", "dependency", "trust", "prediction", "maintenance", "friction")
    skip_prefixes = ("support", "yes", "i like", "i actually")
    skip_fragments = ("smallest validation", "smallest test", "what's", "what is", "would you want")
    objections: list[str] = []
    for text in texts:
        for sent in sentence_candidates(text):
            lowered = sent.lower().strip()
            if lowered.endswith("?") or lowered.startswith(skip_prefixes):
                continue
            if any(fragment in lowered for fragment in skip_fragments):
                continue
            if any(term in lowered for term in objection_terms):
                objections.append(sent)
            if len(objections) >= 6:
                break
        if len(objections) >= 6:
            break

    if optional_count > mandatory_count:
        majority = "Most reactions favored keeping the simulator optional/external rather than mandatory."
    elif mandatory_count > optional_count:
        majority = "Most reactions favored stronger/default integration or automatic checks."
    elif texts:
        majority = "Reactions were mixed or did not converge on a single integration posture."
    else:
        majority = "No useful reactions were produced."

    minority = None
    if optional_count and mandatory_count:
        minority = "A minority signal disagreed with the majority posture; inspect reactions before acting."

    return {
        "majority_signal": majority,
        "minority_signal": minority,
        "top_objections": objections[:6],
        "supporting_reactions": texts[:10],
        "optional_external_signal_count": optional_count,
        "mandatory_or_default_signal_count": mandatory_count,
    }


async def run_oasis(args: argparse.Namespace) -> dict[str, Any]:
    try:
        import oasis
        from oasis import ActionType, DefaultPlatformType, LLMAction, ManualAction
        from camel.models import ModelFactory
        from camel.types import ModelPlatformType, ModelType
    except Exception as exc:  # pragma: no cover - depends on optional package
        raise RuntimeError("Missing optional packages. Install with: uv pip install camel-oasis==0.2.5") from exc

    started = time.time()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    db_path = args.output_dir / "oasis_second_opinion.db"
    if db_path.exists():
        db_path.unlink()

    if args.model_platform != "deepseek" or args.model_type != "deepseek-chat":
        raise ValueError("This smoke adapter currently supports only --model-platform deepseek --model-type deepseek-chat")
    if not os.getenv("DEEPSEEK_API_KEY"):
        raise RuntimeError("DEEPSEEK_API_KEY is missing. Pass --env-file or load Hermes env before running.")

    model = ModelFactory.create(
        model_platform=ModelPlatformType.DEEPSEEK,
        model_type=ModelType.DEEPSEEK_CHAT,
        model_config_dict={"temperature": args.temperature, "max_tokens": args.max_tokens},
    )
    actions_allowed = [
        ActionType.CREATE_COMMENT,
        ActionType.LIKE_POST,
        ActionType.DISLIKE_POST,
        ActionType.DO_NOTHING,
    ]
    graph = await oasis.generate_reddit_agent_graph(
        profile_path=str(args.stakeholders),
        model=model,
        available_actions=actions_allowed,
    )
    agents = list(graph.get_agents())
    env = oasis.make(agent_graph=graph, platform=DefaultPlatformType.REDDIT, database_path=str(db_path))
    await env.reset()

    seed = seed_from_input(args.input, args.question)
    await env.step({agents[0][1]: [ManualAction(ActionType.CREATE_POST, {"content": seed})]})
    for _ in range(args.rounds):
        await env.step({agent: LLMAction() for _, agent in agents[1:]})
    await env.close()

    counts = {name: table_count(db_path, name) for name in ("user", "post", "comment", "trace", "like", "dislike")}
    comments = table_rows(db_path, "comment", limit=100)
    posts = table_rows(db_path, "post", limit=20)
    traces = table_rows(db_path, "trace", limit=200)
    analysis = analyze_reactions(comments)
    pass_gate = counts["comment"] > 0 and counts["trace"] >= len(agents)

    return {
        "schema_version": "sim.external.oasis_second_opinion.1",
        "status": "ok" if pass_gate else "weak",
        "pass_gate": pass_gate,
        "elapsed_sec": round(time.time() - started, 2),
        "model": {"platform": args.model_platform, "type": args.model_type, "max_tokens": args.max_tokens},
        "seed": seed,
        "agent_count": len(agents),
        "action_count": counts["trace"],
        "post_count": counts["post"],
        "comment_count": counts["comment"],
        "like_count": counts["like"],
        "dislike_count": counts["dislike"],
        **analysis,
        "raw_posts": posts,
        "raw_comments": comments,
        "raw_trace_sample": traces[:50],
        "limitations": [
            "Synthetic stakeholder reactions are advisory evidence, not prediction.",
            "OASIS is social-media-action oriented; this adapter summarizes comments into a decision artifact.",
            "Small token budgets can produce technically successful but low-value runs.",
            "Use only when stakeholder/social reaction risk matters.",
        ],
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="External CAMEL/OASIS social-reaction second-opinion smoke adapter")
    parser.add_argument("--input", type=Path, help="Optional Simulation Layer packet or agent_decision_contract.json")
    parser.add_argument("--question", help="Direct seed question; overrides --input extraction")
    parser.add_argument("--stakeholders", type=Path, default=DEFAULT_STAKEHOLDERS)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--env-file", type=Path, action="append", default=[])
    parser.add_argument("--rounds", type=int, default=1)
    parser.add_argument("--max-tokens", type=int, default=1400)
    parser.add_argument("--temperature", type=float, default=0.4)
    parser.add_argument("--model-platform", default="deepseek")
    parser.add_argument("--model-type", default="deepseek-chat")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    _load_default_env()
    for env_file in args.env_file:
        _load_env_file(env_file)
    try:
        result = asyncio.run(run_oasis(args))
    except Exception as exc:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        result = {
            "schema_version": "sim.external.oasis_second_opinion.1",
            "status": "failed",
            "pass_gate": False,
            "error": repr(exc),
            "traceback": traceback.format_exc(),
        }
        (args.output_dir / "social_reaction_second_opinion.json").write_text(
            json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(json.dumps({"status": "failed", "error": repr(exc)}, indent=2), flush=True)
        return 1

    out_path = args.output_dir / "social_reaction_second_opinion.json"
    out_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({
        "status": result["status"],
        "pass_gate": result["pass_gate"],
        "output": str(out_path),
        "agent_count": result["agent_count"],
        "comment_count": result["comment_count"],
        "action_count": result["action_count"],
        "elapsed_sec": result["elapsed_sec"],
    }, indent=2), flush=True)
    return 0 if result["pass_gate"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
