#!/usr/bin/env python3
"""Unified evaluator for XDomainBench"""

from __future__ import annotations

import argparse
import json
import os
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple

from tqdm import tqdm

from scoring import evaluate_turn, scenario_success

try:
    from litellm import completion
except ImportError as exc:  # pragma: no cover
    raise SystemExit(
        "litellm is required. Install dependencies with: pip install -r requirements.txt"
    ) from exc


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run XDomainBench evaluation with reproducible protocol settings."
    )
    parser.add_argument("--dataset-root", type=Path, help="Dataset split root")
    parser.add_argument("--model", type=str, help="Single LiteLLM model ID")
    parser.add_argument("--output-dir", type=Path, default=Path("../outputs"))
    parser.add_argument("--config", type=Path, default=None, help="Path to eval config JSON")
    parser.add_argument("--prompt-templates", type=Path, default=Path("prompt_templates.json"))
    parser.add_argument("--api-key", type=str, default=None)
    parser.add_argument("--api-base", type=str, default=None)
    parser.add_argument("--history", dest="use_history", action="store_true", default=True)
    parser.add_argument("--no-history", dest="use_history", action="store_false")
    parser.add_argument("--max-history-turns", type=int, default=10)
    parser.add_argument("--temperature", type=float, default=1.0)
    parser.add_argument("--top-p", type=float, default=1.0)
    parser.add_argument("--max-tokens", type=int, default=128)
    parser.add_argument("--timeout-seconds", type=int, default=60)
    parser.add_argument("--retries", type=int, default=2)
    parser.add_argument("--session-success-threshold", type=float, default=0.5)
    parser.add_argument("--max-scenarios", type=int, default=None)
    return parser.parse_args()


def load_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_prompt_templates(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {
            "system_base": "You are a helpful assistant.",
            "history_header": "Previous turns (for reference only):",
            "task_contracts": {},
        }
    return load_json(path)


def load_scenarios(dataset_root: Path) -> List[Dict[str, Any]]:
    if not dataset_root.exists():
        raise FileNotFoundError(f"Dataset root does not exist: {dataset_root}")
    scenarios: List[Dict[str, Any]] = []
    json_files = sorted(dataset_root.rglob("*.json"))
    if not json_files:
        raise ValueError(f"No JSON files found under: {dataset_root}")

    for json_file in json_files:
        with json_file.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            continue
        relative_file = str(json_file.relative_to(dataset_root))
        domain_cardinality = json_file.parent.name
        for item in data:
            if isinstance(item, dict):
                item["_source_file"] = relative_file
                item["_domain_cardinality"] = domain_cardinality
                scenarios.append(item)
    return scenarios


def build_messages(
    question: str,
    task_type: str,
    history_pairs: List[Tuple[str, str]],
    templates: Dict[str, Any],
) -> List[Dict[str, str]]:
    contracts = templates.get("task_contracts", {})
    contract_lines = contracts.get(task_type, ["Output only the final answer."])
    user_parts = [question.strip()]
    if history_pairs:
        user_parts.append("")
        user_parts.append(str(templates.get("history_header", "Previous turns:")))
        for i, (q_prev, a_prev) in enumerate(history_pairs, start=1):
            user_parts.append(f"Q{i}: {q_prev}")
            user_parts.append(f"A{i}: {a_prev}")
    user_parts.append("")
    user_parts.extend(contract_lines)
    return [
        {"role": "system", "content": str(templates.get("system_base", "You are a helpful assistant."))},
        {"role": "user", "content": "\n".join(user_parts)},
    ]


def call_model(
    model: str,
    messages: List[Dict[str, str]],
    temperature: float,
    top_p: float,
    max_tokens: int,
    timeout_seconds: int,
    retries: int,
    api_key: str | None,
    api_base: str | None,
) -> str:
    kwargs: Dict[str, Any] = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "top_p": top_p,
        "max_tokens": max_tokens,
        "timeout": timeout_seconds,
    }
    if api_key:
        kwargs["api_key"] = api_key
    if api_base:
        kwargs["api_base"] = api_base

    last_error: Exception | None = None
    for attempt in range(retries + 1):
        try:
            response = completion(**kwargs)
            return response.choices[0].message.content.strip()
        except Exception as exc:  # pragma: no cover
            last_error = exc
            if attempt < retries:
                time.sleep(1.2 * (attempt + 1))
    raise RuntimeError(f"Model call failed after retries: {last_error}")


def metric_block() -> Dict[str, Any]:
    return {"correct": 0, "total": 0, "accuracy": 0.0}


def finalize_metric_blocks(stats: Dict[str, Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for key, block in stats.items():
        total = block["total"]
        acc = (block["correct"] / total) if total else 0.0
        out[key] = {"correct": block["correct"], "total": total, "accuracy": round(acc, 6)}
    return out


def resolve_models(args: argparse.Namespace, config: Dict[str, Any]) -> List[Dict[str, Any]]:
    if config.get("models"):
        resolved: List[Dict[str, Any]] = []
        for m in config["models"]:
            if not m.get("id"):
                continue
            model_api_key = m.get("api_key") or (os.getenv(m["api_key_env"]) if m.get("api_key_env") else None)
            resolved.append(
                {
                    "id": m["id"],
                    "api_key": model_api_key,
                    "api_base": m.get("api_base"),
                }
            )
        if resolved:
            return resolved
    if args.model:
        return [{"id": args.model, "api_key": args.api_key, "api_base": args.api_base}]
    raise ValueError("No model provided. Use --model or provide models in config.")


def run_single_model(
    model_cfg: Dict[str, Any],
    scenarios: List[Dict[str, Any]],
    templates: Dict[str, Any],
    run_dir: Path,
    settings: Dict[str, Any],
) -> Dict[str, Any]:
    model_id = model_cfg["id"]
    model_dir = run_dir / model_id.replace("/", "__")
    model_dir.mkdir(parents=True, exist_ok=True)

    predictions_path = model_dir / "predictions.jsonl"
    summary_path = model_dir / "summary.json"
    complete_results_path = model_dir / "complete_results.json"

    overall_correct = 0
    overall_total = 0
    by_task_type: Dict[str, Dict[str, Any]] = defaultdict(metric_block)
    by_domain_cardinality: Dict[str, Dict[str, Any]] = defaultdict(metric_block)
    token_precision_sum = 0.0
    token_recall_sum = 0.0
    token_f1_sum = 0.0
    scenario_successes: List[bool] = []
    complete_results: List[Dict[str, Any]] = []

    with predictions_path.open("w", encoding="utf-8") as pred_file:
        for scenario in tqdm(scenarios, desc=f"Evaluating {model_id}"):
            turns = scenario.get("turns", [])
            history_pairs: List[Tuple[str, str]] = []
            turn_accuracies: List[float] = []
            scenario_id = scenario.get("scenario_id", "unknown")
            domain_cardinality = scenario.get("_domain_cardinality", "unknown")
            scenario_record: Dict[str, Any] = {
                "scenario_id": scenario_id,
                "source_file": scenario.get("_source_file"),
                "domain_cardinality": domain_cardinality,
                "is_cross_domain": bool(scenario.get("is_cross_domain", False)),
                "domain": scenario.get("domain"),
                "cross_domains": scenario.get("cross_domains", []),
                "difficulty_pattern": scenario.get("difficulty_pattern"),
                "weight_pattern": scenario.get("weight_pattern"),
                "num_turns": len(turns),
                "turn_evaluations": [],
            }

            for turn in turns:
                prompt = str(turn.get("prompt", ""))
                expected = turn.get("answer")
                task_type = str(turn.get("task_type", "factual"))
                turn_id = int(turn.get("turn", 0))
                history = history_pairs[-settings["max_history_turns"] :] if settings["use_history"] else []
                messages = build_messages(prompt, task_type, history, templates)

                call_error = None
                try:
                    prediction = call_model(
                        model=model_id,
                        messages=messages,
                        temperature=settings["temperature"],
                        top_p=settings["top_p"],
                        max_tokens=settings["max_tokens"],
                        timeout_seconds=settings["timeout_seconds"],
                        retries=settings["retries"],
                        api_key=model_cfg.get("api_key"),
                        api_base=model_cfg.get("api_base"),
                    )
                except Exception as exc:
                    prediction = ""
                    call_error = str(exc)
                turn_eval = evaluate_turn(prediction, expected, task_type)
                history_pairs.append((prompt, prediction))
                turn_accuracies.append(turn_eval["accuracy"])

                overall_total += 1
                overall_correct += int(turn_eval["is_correct"])
                by_task_type[task_type]["total"] += 1
                by_task_type[task_type]["correct"] += int(turn_eval["is_correct"])
                by_domain_cardinality[domain_cardinality]["total"] += 1
                by_domain_cardinality[domain_cardinality]["correct"] += int(turn_eval["is_correct"])
                token_precision_sum += turn_eval["token_precision"]
                token_recall_sum += turn_eval["token_recall"]
                token_f1_sum += turn_eval["token_f1"]

                record = {
                    "scenario_id": scenario_id,
                    "turn": turn_id,
                    "task_type": task_type,
                    "domain_cardinality": domain_cardinality,
                    "source_file": scenario.get("_source_file"),
                    "prompt": prompt,
                    "prediction": prediction,
                    "expected": expected,
                    "parsed_prediction": turn_eval["parsed_prediction"],
                    "is_correct": turn_eval["is_correct"],
                    "accuracy": turn_eval["accuracy"],
                    "token_precision": turn_eval["token_precision"],
                    "token_recall": turn_eval["token_recall"],
                    "token_f1": turn_eval["token_f1"],
                    "call_error": call_error,
                }
                pred_file.write(json.dumps(record, ensure_ascii=False) + "\n")
                scenario_record["turn_evaluations"].append(record)

            scenario_ok = scenario_success(
                turn_accuracies, threshold=settings["session_success_threshold"]
            )
            scenario_successes.append(scenario_ok)
            scenario_record["scenario_accuracy"] = (
                round(sum(turn_accuracies) / len(turn_accuracies), 6) if turn_accuracies else 0.0
            )
            scenario_record["session_success"] = scenario_ok
            complete_results.append(scenario_record)

    with complete_results_path.open("w", encoding="utf-8") as f:
        json.dump(complete_results, f, ensure_ascii=False, indent=2)

    overall_accuracy = (overall_correct / overall_total) if overall_total else 0.0
    summary = {
        "run_id": run_dir.name,
        "timestamp": datetime.now().isoformat(),
        "config": {
            **settings,
            "dataset_root": settings["dataset_root"],
            "model": model_id,
            "api_base_provided": bool(model_cfg.get("api_base")),
            "api_key_provided": bool(model_cfg.get("api_key")),
        },
        "metrics": {
            "overall": {
                "correct": overall_correct,
                "total": overall_total,
                "accuracy": round(overall_accuracy, 6),
            },
            "token_level": {
                "precision": round(token_precision_sum / overall_total, 6) if overall_total else 0.0,
                "recall": round(token_recall_sum / overall_total, 6) if overall_total else 0.0,
                "f1": round(token_f1_sum / overall_total, 6) if overall_total else 0.0,
            },
            "session_success": {
                "threshold": settings["session_success_threshold"],
                "success_rate": round(
                    (sum(1 for x in scenario_successes if x) / len(scenario_successes)),
                    6,
                )
                if scenario_successes
                else 0.0,
                "total_scenarios": len(scenario_successes),
            },
            "by_task_type": finalize_metric_blocks(by_task_type),
            "by_domain_cardinality": finalize_metric_blocks(by_domain_cardinality),
        },
        "artifacts": {
            "summary_json": str(summary_path),
            "predictions_jsonl": str(predictions_path),
            "complete_results_json": str(complete_results_path),
        },
    }
    with summary_path.open("w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    return summary


def main() -> None:
    args = parse_args()
    config: Dict[str, Any] = {}
    if args.config:
        config = load_json(args.config.resolve())

    dataset_root = (args.dataset_root or Path(config.get("dataset_root", ""))).resolve()
    if not str(dataset_root):
        raise ValueError("Dataset root is required via --dataset-root or config.")
    scenarios = load_scenarios(dataset_root)
    max_scenarios = args.max_scenarios if args.max_scenarios is not None else config.get("max_scenarios")
    if max_scenarios is not None:
        scenarios = scenarios[: int(max_scenarios)]

    templates = load_prompt_templates((args.prompt_templates if args.prompt_templates else Path("prompt_templates.json")).resolve())
    models = resolve_models(args, config)

    output_dir = (args.output_dir or Path(config.get("output_dir", "../outputs"))).resolve()
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = output_dir / f"run_{run_id}"
    run_dir.mkdir(parents=True, exist_ok=True)

    settings = {
        "dataset_root": str(dataset_root),
        "use_history": bool(config.get("use_history", args.use_history)),
        "max_history_turns": int(config.get("max_history_turns", args.max_history_turns)),
        "temperature": float(config.get("temperature", args.temperature)),
        "top_p": float(config.get("top_p", args.top_p)),
        "max_tokens": int(config.get("max_tokens", args.max_tokens)),
        "timeout_seconds": int(config.get("timeout_seconds", args.timeout_seconds)),
        "retries": int(config.get("retries", args.retries)),
        "session_success_threshold": float(
            config.get("session_success_threshold", args.session_success_threshold)
        ),
    }

    all_summaries: Dict[str, Any] = {}
    for model_cfg in models:
        summary = run_single_model(
            model_cfg=model_cfg,
            scenarios=scenarios,
            templates=templates,
            run_dir=run_dir,
            settings=settings,
        )
        all_summaries[model_cfg["id"]] = summary["metrics"]["overall"]["accuracy"]

    leaderboard_path = run_dir / "leaderboard.json"
    with leaderboard_path.open("w", encoding="utf-8") as f:
        json.dump(
            {
                "run_id": run_id,
                "models": all_summaries,
                "sorted": sorted(all_summaries.items(), key=lambda x: x[1], reverse=True),
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    print(f"Run complete: {run_dir}")
    print(f"Evaluated models: {len(models)}")


if __name__ == "__main__":
    main()
