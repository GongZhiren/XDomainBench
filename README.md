# XDomainBench

![License](https://img.shields.io/badge/license-MIT-green.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)
![Release Scope](https://img.shields.io/badge/release-dataset%20%2B%20evaluation-purple.svg)

**XDomainBench** is an open benchmark for diagnosing reasoning collapse in high-dimensional scientific knowledge composition.

This open-source release intentionally focuses on:
- benchmark datasets (`full_dataset` + `small_dataset`)
- a unified, reproducible evaluation runner
- history-aware evaluation (**enabled by default**)
- multi-provider model API support via `litellm`

## Highlights

- **Two evaluation scales**
  - `dataset/full_dataset`: full benchmark set
  - `dataset/small_dataset`: lightweight set for fast iteration
- **Unified evaluator**
  - single CLI: `evaluation/run_evaluation.py`
  - default history mode with configurable history window (default covers full sessions)
  - config-driven reproducible runs (`evaluation/eval_config.example.json`)
  - versioned prompt contracts (`evaluation/prompt_templates.json`)
- **Privacy-conscious release**
  - no local machine paths in docs
  - no hardcoded API keys
  - environment-based credential workflow

Current dataset scale:
- `full_dataset`: 64 JSON files, 8,598 scenarios, 52,582 turns
- `small_dataset`: 64 JSON files, 1,137 scenarios, 6,659 turns

## Quick Links

- Dataset on Hugging Face: [https://huggingface.co/datasets/ZHIREN001/XDomainBench](https://huggingface.co/datasets/ZHIREN001/XDomainBench)
- Project website: [https://gongzhiren.github.io/XDomainBench-website/](https://gongzhiren.github.io/XDomainBench-website/)
- Project website source: `website/`
- Dataset usage: `dataset/README.md`
- Evaluation usage: `evaluation/README.md`
- Citation metadata: `CITATION.cff`

## Repository Layout

```text
XDomainBench/
├── dataset/
│   ├── full_dataset/
│   ├── small_dataset/
│   └── README.md
├── evaluation/
│   ├── run_evaluation.py
│   ├── scoring.py
│   ├── prompt_templates.json
│   ├── eval_config.example.json
│   ├── model_registry.example.json
│   ├── requirements.txt
│   └── README.md
├── website/
│   ├── index.html
│   ├── styles.css
│   ├── script.js
│   ├── assets/
│   └── README.md
├── .env.example
├── .gitignore
├── CITATION.cff
├── LICENSE
└── README.md
```

## Quick Start

### 1) Install dependencies

```bash
cd evaluation
pip install -r requirements.txt
```

### 2) Configure API credentials

```bash
export OPENAI_API_KEY="your_key_here"
export ANTHROPIC_API_KEY="your_key_here"
export GEMINI_API_KEY="your_key_here"
```

### 3) Run on the small split

```bash
python run_evaluation.py \
  --dataset-root ../dataset/small_dataset \
  --model gpt-4o-mini \
  --output-dir ../outputs
```

Or run with a reproducible JSON config:

```bash
python run_evaluation.py --config eval_config.example.json
```

### 4) Run on the full split

```bash
python run_evaluation.py \
  --dataset-root ../dataset/full_dataset \
  --model anthropic/claude-3-7-sonnet-latest \
  --output-dir ../outputs
```

### 5) Disable history (optional ablation)

```bash
python run_evaluation.py \
  --dataset-root ../dataset/small_dataset \
  --model gpt-4o-mini \
  --no-history \
  --output-dir ../outputs
```

## Model API Configuration

`run_evaluation.py` uses `litellm`, so many providers are available through model strings:
- OpenAI: `gpt-4o-mini`
- Anthropic: `anthropic/claude-3-7-sonnet-latest`
- Gemini: `gemini/gemini-2.5-pro`
- OpenAI-compatible endpoints via `--api-base`

Paper-aligned default runtime:
- `temperature=1.0`
- `top_p=1.0`
- `timeout_seconds=60`

### Paper Model Roster (Supported)

The paper evaluates these model families, and all are supported by the current evaluator through LiteLLM-compatible model IDs:
- OpenAI: GPT-5.2, GPT-5-mini
- Anthropic: Claude 4.5 Sonnet, Claude 4.5 Haiku
- Google: Gemini 2.5 Flash, Gemini 2.0 Flash
- Qwen: Qwen2.5-72B, Qwen2.5-14B, Qwen2.5-7B, Qwen3-Next-80B
- Meta: Llama-3.1-8B, Llama-3.2-3B
- Google Gemma: Gemma-2-2B-IT
- Mistral: Mixtral-8x7B

In practice, exact model IDs vary by provider endpoint. Use your provider-specific LiteLLM model string while keeping the same benchmark protocol.

Example:

```bash
python run_evaluation.py \
  --dataset-root ../dataset/small_dataset \
  --model openai/gpt-4o-mini \
  --api-base https://your-endpoint.example/v1 \
  --api-key your_api_key \
  --output-dir ../outputs
```

## Output Artifacts

Each run writes to a timestamped folder:
- `leaderboard.json`: model ranking in the run
- `<model_dir>/summary.json`: configuration and aggregate metrics
- `<model_dir>/predictions.jsonl`: turn-level predictions with correctness flags
- `<model_dir>/complete_results.json`: scenario-grouped complete result records

## Paper

```bibtex
@inproceedings{gong2026xdomainbench,
  title     = {{XD}omainBench: Diagnosing Reasoning Collapse in High-Dimensional Scientific Knowledge Composition},
  author    = {Gong, Zhiren and Wu, Tiantong and Zhang, Jiaming and Zhang, Fuyao and Wang, Che and Hao, Yurong and Hou, Yikun and Foo, Ping and Zhao, Yilei and Huang, Fei and Yuen, Chau and Lim, Wei Yang Bryan},
  booktitle = {Forty-third International Conference on Machine Learning},
  year      = {2026},
  url       = {https://openreview.net/forum?id=U8x5SYtT5b}
}
```

## License

This project is released under the MIT License. See `LICENSE`.
