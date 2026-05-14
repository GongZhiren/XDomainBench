"""Scoring utilities for XDomainBench evaluation."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Tuple


ALLOWED_TASK_TYPES = {"factual", "reasoning", "code", "multiple_choice"}


def normalize_text(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\s]", "", text)
    return text


def extract_choice_letter(text: str) -> str:
    if not text:
        return ""
    candidate = text.strip().upper()
    direct_match = re.search(r"\b([A-H])\b", candidate)
    if direct_match:
        return direct_match.group(1)
    answer_match = re.search(
        r"(?:answer|option|choice)\s*(?:is|:)?\s*([A-H])\b", candidate, flags=re.IGNORECASE
    )
    if answer_match:
        return answer_match.group(1).upper()
    return ""


def to_expected_list(answer: Any) -> List[str]:
    if isinstance(answer, str):
        return [answer]
    if isinstance(answer, list):
        return [str(x) for x in answer if isinstance(x, (str, int, float))]
    if answer is None:
        return []
    return [str(answer)]


def _tokenize(text: str) -> List[str]:
    norm = normalize_text(text)
    if not norm:
        return []
    return norm.split()


def token_metrics(prediction: str, expected: Any) -> Dict[str, float]:
    expected_candidates = to_expected_list(expected)
    pred_tokens = _tokenize(prediction)
    if not pred_tokens or not expected_candidates:
        return {"token_precision": 0.0, "token_recall": 0.0, "token_f1": 0.0}

    best = {"token_precision": 0.0, "token_recall": 0.0, "token_f1": 0.0}
    pred_set = set(pred_tokens)
    for exp in expected_candidates:
        exp_tokens = _tokenize(exp)
        if not exp_tokens:
            continue
        exp_set = set(exp_tokens)
        overlap = len(pred_set & exp_set)
        precision = overlap / len(pred_set) if pred_set else 0.0
        recall = overlap / len(exp_set) if exp_set else 0.0
        f1 = 0.0
        if precision + recall > 0:
            f1 = 2 * precision * recall / (precision + recall)
        if f1 > best["token_f1"]:
            best = {
                "token_precision": round(precision, 6),
                "token_recall": round(recall, 6),
                "token_f1": round(f1, 6),
            }
    return best


def exact_or_semantic_match(prediction: str, expected: Any, task_type: str) -> Tuple[bool, str]:
    expected_list = to_expected_list(expected)
    if not expected_list:
        return False, ""

    if task_type == "multiple_choice":
        pred_letter = extract_choice_letter(prediction)
        expected_letters = {extract_choice_letter(item) for item in expected_list}
        expected_letters = {x for x in expected_letters if x}
        return bool(pred_letter and pred_letter in expected_letters), pred_letter

    pred_norm = normalize_text(prediction)
    if not pred_norm:
        return False, ""

    expected_norm = [normalize_text(item) for item in expected_list if normalize_text(item)]
    if not expected_norm:
        return False, ""

    for target in expected_norm:
        if pred_norm == target:
            return True, pred_norm
        if len(target) >= 4 and (target in pred_norm or pred_norm in target):
            return True, pred_norm
    return False, pred_norm


def evaluate_turn(prediction: str, expected: Any, task_type: str) -> Dict[str, Any]:
    task = task_type if task_type in ALLOWED_TASK_TYPES else "factual"
    is_correct, parsed_prediction = exact_or_semantic_match(prediction, expected, task)
    token_level = token_metrics(prediction, expected)
    return {
        "task_type": task,
        "is_correct": is_correct,
        "accuracy": 1.0 if is_correct else 0.0,
        "parsed_prediction": parsed_prediction,
        **token_level,
    }


def scenario_success(turn_accuracies: List[float], threshold: float = 0.5) -> bool:
    if not turn_accuracies:
        return False
    return (sum(turn_accuracies) / len(turn_accuracies)) >= threshold

