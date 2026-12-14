<div align="center">

# XDomainBench

### Diagnosing Reasoning Collapse in High-Dimensional Scientific Knowledge Composition

**XDomainBench is an open benchmark that stress-tests large models on cross-domain
scientific knowledge composition — combining concepts across fields — to reveal
where and why reasoning collapses as compositional complexity grows.**

<p align="center">
  <a href="https://gongzhiren.github.io/personal-website/"><strong>Zhiren Gong</strong></a>, Tiantong Wu, Jiaming Zhang, Fuyao Zhang, Che Wang, Yurong Hao, Yikun Hou, Foo Ping, Yilei Zhao, Fei Huang, Chau Yuen, Wei Yang Bryan Lim
</p>

<table>
  <tr>
    <td align="center">
      <a href="https://proceedings.mlr.press/v306/zhiren26b.html"><strong>📄 Read the paper</strong></a><br>
      <sub>ICML 2026 · method &amp; full results</sub>
    </td>
    <td align="center">
      <a href="https://gongzhiren.github.io/XDomainBench-website/"><strong>🌐 Explore the project</strong></a><br>
      <a href="https://gongzhiren.github.io/XDomainBench-website/tutorial.html"><sub>Watch the tutorial</sub></a>
    </td>
    <td align="center">
      <a href="https://huggingface.co/datasets/ZHIREN001/XDomainBench"><strong>🤗 Get the dataset</strong></a><br>
      <sub>Full + small splits on the Hub</sub>
    </td>
    <td align="center">
      <a href="#quick-start"><strong>⚡ Run the evaluator</strong></a><br>
      <sub>One reproducible CLI, any provider</sub>
    </td>
  </tr>
</table>

[![Paper](https://img.shields.io/badge/OpenReview-U8x5SYtT5b-b31b1b.svg)](https://openreview.net/forum?id=U8x5SYtT5b)
[![Venue](https://img.shields.io/badge/ICML-2026-8a2be2.svg)](https://proceedings.mlr.press/v306/zhiren26b.html)
[![Dataset](https://img.shields.io/badge/🤗_dataset-XDomainBench-yellow.svg)](https://huggingface.co/datasets/ZHIREN001/XDomainBench)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

[Highlights](#highlights) · [Dataset](#dataset) · [Quick start](#quick-start) · [Models](#model-api-configuration) · [Outputs](#output-artifacts) · [Citation](#citation)

</div>

<p align="center">
  <img src="assets/overview.png" alt="XDomainBench: high-quality data construction, interdisciplinary richness, content complexity, and diagnosability of reasoning collapse" width="100%">
</p>

<p align="center"><em>XDomainBench pairs a high-quality, interdisciplinary, difficulty-controlled dataset with a diagnosis protocol that surfaces cross-domain reasoning collapse and joint-reasoning limitations.</em></p>

## News

- **2026 — ICML release.** Public dataset (`full` + `small`), a unified reproducible
  evaluation runner with history-aware scoring, and multi-provider model support via `litellm`.

## Why XDomainBench?

Most benchmarks probe knowledge one field at a time. Real scientific reasoning is
**compositional** — it fuses concepts across domains. XDomainBench isolates exactly
that axis and turns a diffuse failure mode into a measurable, diagnosable signal:

- **Cross-domain composition** — scenarios deliberately combine concepts from
  different scientific fields, scaling compositional complexity in a controlled way.
- **Collapse diagnosis** — the protocol pinpoints *where* and *why* accuracy drops as
  domains are composed, rather than reporting a single opaque score.
- **Reproducible by construction** — one CLI, config-driven runs, versioned prompt
  contracts, and history-aware evaluation enabled by default.

The release is privacy-conscious: no local machine paths, no hardcoded keys, and an
environment-based credential workflow.

## Highlights

<table>
  <tr>
    <td align="center"><strong>20 domains</strong><br><sub>6 scientific categories</sub></td>
    <td align="center"><strong>8,598</strong><br><sub>scenarios (full split)</sub></td>
    <td align="center"><strong>52,582</strong><br><sub>turns (full split)</sub></td>
    <td align="center"><strong>4 task types</strong><br><sub>× 5 difficulty levels</sub></td>
  </tr>
</table>

- **Two evaluation scales** — `dataset/full_dataset` (full benchmark) and
  `dataset/small_dataset` (lightweight, for fast iteration).
- **Unified evaluator** — a single CLI (`evaluation/run_evaluation.py`), default
  history mode with a configurable window, config-driven runs
  (`evaluation/eval_config.example.json`), and versioned prompt contracts
  (`evaluation/prompt_templates.json`).
- **Multi-provider** — model access through `litellm` model strings (OpenAI,
  Anthropic, Gemini, and OpenAI-compatible endpoints).

## Dataset

| Split | Files | Scenarios | Turns |
|---|---|---|---|
| `dataset/full_dataset` | 64 | 8,598 | 52,582 |
| `dataset/small_dataset` | 64 | 1,137 | 6,659 |

- **On the Hub:** [huggingface.co/datasets/ZHIREN001/XDomainBench](https://huggingface.co/datasets/ZHIREN001/XDomainBench)
- **Dataset usage:** [`dataset/README.md`](dataset/README.md) · **Evaluation usage:** [`evaluation/README.md`](evaluation/README.md)

<details>
<summary><strong>Repository layout</strong></summary>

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
├── website/            # project website source
├── .env.example
├── CITATION.cff
├── LICENSE
└── README.md
```

</details>

## Quick start

**1. Install**

```bash
cd evaluation
pip install -r requirements.txt
```

**2. Configure API credentials**

```bash
export OPENAI_API_KEY="your_key_here"
export ANTHROPIC_API_KEY="your_key_here"
export GEMINI_API_KEY="your_key_here"
```

**3. Run on the small split**

```bash
python run_evaluation.py \
  --dataset-root ../dataset/small_dataset \
  --model gpt-4o-mini \
  --output-dir ../outputs
```

Or with a reproducible JSON config:

```bash
python run_evaluation.py --config eval_config.example.json
```

**4. Run on the full split**

```bash
python run_evaluation.py \
  --dataset-root ../dataset/full_dataset \
  --model anthropic/claude-3-7-sonnet-latest \
  --output-dir ../outputs
```

**5. Disable history (optional ablation)**

```bash
python run_evaluation.py \
  --dataset-root ../dataset/small_dataset \
  --model gpt-4o-mini \
  --no-history \
  --output-dir ../outputs
```

## Model API configuration

`run_evaluation.py` uses `litellm`, so many providers are available through model strings:

- OpenAI — `gpt-4o-mini`
- Anthropic — `anthropic/claude-3-7-sonnet-latest`
- Gemini — `gemini/gemini-2.5-pro`
- OpenAI-compatible endpoints — via `--api-base`

Paper-aligned default runtime: `temperature=1.0`, `top_p=1.0`, `timeout_seconds=60`.

<details>
<summary><strong>Paper model roster (all supported via LiteLLM model IDs)</strong></summary>

- **OpenAI** — GPT-5.2, GPT-5-mini
- **Anthropic** — Claude 4.5 Sonnet, Claude 4.5 Haiku
- **Google** — Gemini 2.5 Flash, Gemini 2.0 Flash
- **Qwen** — Qwen2.5-72B, Qwen2.5-14B, Qwen2.5-7B, Qwen3-Next-80B
- **Meta** — Llama-3.1-8B, Llama-3.2-3B
- **Gemma** — Gemma-2-2B-IT
- **Mistral** — Mixtral-8x7B

Exact model IDs vary by provider endpoint — use your provider-specific LiteLLM model
string while keeping the same benchmark protocol:

```bash
python run_evaluation.py \
  --dataset-root ../dataset/small_dataset \
  --model openai/gpt-4o-mini \
  --api-base https://your-endpoint.example/v1 \
  --api-key your_api_key \
  --output-dir ../outputs
```

</details>

## Output artifacts

Each run writes to a timestamped folder:

- `leaderboard.json` — model ranking for the run
- `<model_dir>/summary.json` — configuration and aggregate metrics
- `<model_dir>/predictions.jsonl` — turn-level predictions with correctness flags
- `<model_dir>/complete_results.json` — scenario-grouped complete records

## Citation

```bibtex
@inproceedings{gong2026xdomainbench,
  title     = {{XD}omainBench: Diagnosing Reasoning Collapse in High-Dimensional Scientific Knowledge Composition},
  author    = {Gong, Zhiren and Wu, Tiantong and Zhang, Jiaming and Zhang, Fuyao and Wang, Che and Hao, Yurong and Hou, Yikun and Foo, Ping and Zhao, Yilei and Huang, Fei and Yuen, Chau and Lim, Wei Yang Bryan},
  booktitle = {Proceedings of the 43rd International Conference on Machine Learning},
  year      = {2026},
  series    = {Proceedings of Machine Learning Research},
  volume    = {306},
  pages     = {164145--164185},
  url       = {https://proceedings.mlr.press/v306/zhiren26b.html}
}
```

## License

Released under the MIT License. See [`LICENSE`](LICENSE).
