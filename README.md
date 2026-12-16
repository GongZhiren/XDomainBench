<p align="center">
  <a name="xdomainbench"></a>
  <a href="https://gongzhiren.github.io/XDomainBench-website/"><img src="assets/banner.png" width="100%" alt="XDomainBench project page"></a>
</p>

<h2 align="center">Diagnosing Reasoning Collapse in High-Dimensional Scientific Knowledge Composition</h2>

<p align="center">
  XDomainBench tests how reasoning changes as a task draws on more scientific fields.<br>
  <strong>20 domains</strong> · 8,598 scenarios · 52,582 turns in the full benchmark
</p>

<p align="center">
  <a href="https://gongzhiren.github.io/personal-website/"><strong>Zhiren&nbsp;Gong</strong></a> · Tiantong&nbsp;Wu · Jiaming&nbsp;Zhang · Fuyao&nbsp;Zhang · Che&nbsp;Wang · Yurong&nbsp;Hao · Yikun&nbsp;Hou · Foo&nbsp;Ping · Yilei&nbsp;Zhao · Fei&nbsp;Huang · Chau&nbsp;Yuen · Wei&nbsp;Yang&nbsp;Bryan&nbsp;Lim
</p>

<div align="center">
<table>
  <tr>
    <td align="center" width="230">
      <a href="https://proceedings.mlr.press/v306/zhiren26b.html"><strong>📄 Paper</strong></a><br>
      <sub>ICML 2026</sub>
    </td>
    <td align="center" width="230">
      <a href="https://gongzhiren.github.io/XDomainBench-website/"><strong>🌐 Project</strong></a><br>
      <sub><a href="https://gongzhiren.github.io/XDomainBench-website/tutorial.html">Tutorial</a></sub>
    </td>
    <td align="center" width="230">
      <a href="https://huggingface.co/datasets/ZHIREN001/XDomainBench"><strong>🤗 Data</strong></a><br>
      <sub><a href="#dataset">Full + small</a></sub>
    </td>
  </tr>
</table>

[![Paper](https://img.shields.io/badge/OpenReview-Forum-536179.svg?style=flat-square)](https://openreview.net/forum?id=U8x5SYtT5b)
[![Venue](https://img.shields.io/badge/ICML-2026-8a2be2.svg?style=flat-square)](https://proceedings.mlr.press/v306/zhiren26b.html)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg?style=flat-square)](https://www.python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-078579.svg?style=flat-square)](LICENSE)

[**Highlights**](#highlights) · [**Splits**](#dataset) · [**Quick&nbsp;start**](#quick-start) · [**Models**](#model-api-configuration) · [**Outputs**](#output-artifacts) · [**Citation**](#citation)

</div>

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

<p align="center">
  <img src="assets/overview.png" alt="XDomainBench: high-quality data construction, interdisciplinary richness, content complexity, and diagnosability of reasoning collapse" width="100%">
</p>

<p align="center"><em>XDomainBench pairs a high-quality, interdisciplinary, difficulty-controlled dataset with a diagnosis protocol that surfaces cross-domain reasoning collapse and joint-reasoning limitations.</em></p>

## Highlights

<table>
  <tr>
    <td align="center"><strong>20 domains</strong><br><sub>6 scientific categories</sub></td>
    <td align="center"><strong>8,598</strong><br><sub>scenarios (full split)</sub></td>
    <td align="center"><strong>52,582</strong><br><sub>turns (full split)</sub></td>
    <td align="center"><strong>4 task types</strong><br><sub>× 5 difficulty levels</sub></td>
  </tr>
</table>

- **Two evaluation scales** — [`dataset/full_dataset`](dataset/full_dataset) (full benchmark) and
  [`dataset/small_dataset`](dataset/small_dataset) (lightweight, for fast iteration).
- **Unified evaluator** — a single CLI ([`evaluation/run_evaluation.py`](evaluation/run_evaluation.py)), default
  history mode with a configurable window, config-driven runs
  ([`evaluation/eval_config.example.json`](evaluation/eval_config.example.json)), and versioned prompt contracts
  ([`evaluation/prompt_templates.json`](evaluation/prompt_templates.json)).
- **Multi-provider** — model access through `litellm` model strings (OpenAI,
  Anthropic, Gemini, and OpenAI-compatible endpoints).

## Dataset

| Split | Files | Scenarios | Turns |
|---|---|---|---|
| [`dataset/full_dataset`](dataset/full_dataset) | 64 | 8,598 | 52,582 |
| [`dataset/small_dataset`](dataset/small_dataset) | 64 | 1,137 | 6,659 |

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

Use the [small split](#dataset) for a first run. The same evaluator handles both splits.
The examples use relative paths and read credentials from environment variables.

**1. Install**

```bash
cd evaluation
pip install -r requirements.txt
```

**2. Configure API credentials**

Set only the key for the provider you use. Keep credentials out of configuration files.
Choose an available [LiteLLM model ID](#model-api-configuration) for the runs below.

```bash
export XDOMAIN_MODEL="gpt-4o-mini"  # Example for OpenAI
export OPENAI_API_KEY="your_key_here"
# For a different provider, change XDOMAIN_MODEL and set its key instead.
# export ANTHROPIC_API_KEY="your_key_here"
# export GEMINI_API_KEY="your_key_here"
```

**3. Run on the small split**

```bash
python run_evaluation.py \
  --dataset-root ../dataset/small_dataset \
  --model "${XDOMAIN_MODEL:?Set XDOMAIN_MODEL first}" \
  --output-dir ../outputs
```

For a reproducible run, first edit [the JSON template](evaluation/eval_config.example.json).
Keep only the models you intend to run and replace the retired Claude 3.7 ID.
The evaluator runs every entry in `models`, which takes precedence over `--model`.

```bash
python run_evaluation.py --config eval_config.example.json
```

**4. Run on the full split**

```bash
python run_evaluation.py \
  --dataset-root ../dataset/full_dataset \
  --model "${XDOMAIN_MODEL:?Set XDOMAIN_MODEL first}" \
  --output-dir ../outputs
```

**5. Disable history (optional ablation)**

```bash
python run_evaluation.py \
  --dataset-root ../dataset/small_dataset \
  --model "${XDOMAIN_MODEL:?Set XDOMAIN_MODEL first}" \
  --no-history \
  --output-dir ../outputs
```

## Model API configuration

`run_evaluation.py` uses `litellm`. For Anthropic and Gemini, prefix the model ID with
`anthropic/` or `gemini/`. Use the same model ID and endpoint when comparing splits.

For reproducibility, check the provider’s model lifecycle before reusing these example IDs.

- OpenAI — `gpt-4o-mini` · [model lifecycle](https://developers.openai.com/api/docs/deprecations)
- Anthropic — `anthropic/claude-3-7-sonnet-latest` · [retired on the Claude API](https://platform.claude.com/docs/en/about-claude/model-deprecations)
- Gemini — `gemini/gemini-2.5-pro` · [may route to a different model](https://ai.google.dev/gemini-api/docs/deprecations)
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

## News

- **2026 — ICML release.** Public dataset (`full` + `small`), a unified reproducible
  evaluation runner with history-aware scoring, and multi-provider model support via `litellm`.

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
