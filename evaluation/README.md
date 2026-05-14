# Evaluation Guide

## Features

- Unified evaluation entrypoint: `run_evaluation.py`
- History context enabled by default
- Configurable history window (`--max-history-turns`, default `10`)
- Works with many model APIs via `litellm`
- Reproducible protocol configuration via JSON config
- Prompt templates stored as versioned files
- Relative-path friendly outputs

## Files in this folder

- `run_evaluation.py`: evaluation runner (single-model and multi-model modes)
- `scoring.py`: task-aware scoring, token-level metrics, session success metric
- `prompt_templates.json`: protocol prompt contracts
- `eval_config.example.json`: reproducible run config template
- `model_registry.example.json`: paper model family mapping examples
- `requirements.txt`: dependencies

## Install

Requires **Python 3.10+** (evaluator uses modern type syntax).

```bash
cd evaluation
pip install -r requirements.txt
```

## Basic Usage

```bash
python run_evaluation.py \
  --dataset-root ../dataset/small_dataset \
  --model gpt-4o-mini \
  --output-dir ../outputs
```

## Reproducible Config Mode (Recommended)

```bash
python run_evaluation.py --config eval_config.example.json
```

You can define multiple models in one config, and the runner will evaluate all of them in one run and produce a `leaderboard.json`.

## Core Arguments

- `--dataset-root`: root directory of selected dataset split
- `--model`: model identifier (LiteLLM format)
- `--output-dir`: output root directory
- `--config`: JSON config path for reproducible runs
- `--prompt-templates`: prompt template JSON path
- `--history` / `--no-history`: history is on by default
- `--max-history-turns`: number of prior QA pairs used as context (default: `10`, covering full sessions in this release)
- `--api-key`: optional API key argument
- `--api-base`: optional custom API base URL
- `--temperature`: generation temperature (default: `1.0`)
- `--top-p`: nucleus sampling top-p (default: `1.0`)
- `--max-tokens`: max generation tokens per turn (default: `128`)
- `--max-scenarios`: optional cap for quick testing
- `--session-success-threshold`: threshold for `SessionSuccess@tau` (default: `0.5`)

Paper-aligned defaults in this evaluator follow the benchmark protocol:
- `temperature=1.0`
- `top_p=1.0`
- `timeout_seconds=60`

## Provider Examples

```bash
# Anthropic
python run_evaluation.py \
  --dataset-root ../dataset/small_dataset \
  --model anthropic/claude-3-7-sonnet-latest \
  --output-dir ../outputs
```

```bash
# Gemini
python run_evaluation.py \
  --dataset-root ../dataset/small_dataset \
  --model gemini/gemini-2.5-pro \
  --output-dir ../outputs
```

```bash
# OpenAI-compatible endpoint
python run_evaluation.py \
  --dataset-root ../dataset/small_dataset \
  --model openai/gpt-4o-mini \
  --api-base https://your-endpoint.example/v1 \
  --api-key your_api_key \
  --output-dir ../outputs
```

## Paper Model Families

The ICML paper reports results on these families:
- OpenAI GPT-5.2 / GPT-5-mini
- Claude 4.5 Sonnet / Haiku
- Gemini 2.5 Flash / 2.0 Flash
- Qwen2.5 (72B/14B/7B), Qwen3-Next-80B
- Llama-3.1-8B, Llama-3.2-3B
- Gemma-2-2B-IT
- Mixtral-8x7B

All are runnable via this script when exposed through your endpoint and valid LiteLLM model IDs.

## Output Files

Each run generates:
- `leaderboard.json`: model ranking by overall accuracy
- `<model_dir>/summary.json`: overall, grouped, token-level, session-success metrics
- `<model_dir>/predictions.jsonl`: one line per turn with prediction and scoring fields
- `<model_dir>/complete_results.json`: scenario-grouped full results for detailed analysis and debugging

If a model/API call fails for a turn, the runner keeps going and records the error in output files (field: `call_error`), so users still receive complete run artifacts.
