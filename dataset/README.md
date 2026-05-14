---
license: mit
language:
  - en
pretty_name: XDomainBench
tags:
  - benchmark
  - reasoning
  - multi-domain
  - scientific-reasoning
  - dialogue
task_categories:
  - text-generation
size_categories:
  - 10K<n<100K
---

# Dataset Guide

This folder provides two benchmark options:

- `full_dataset/`: full benchmark set for comprehensive evaluation
- `small_dataset/`: compact subset for rapid iteration and debugging

## Hugging Face hub

The same files are mirrored on the Hub as a **file-based dataset** (JSON shards), not a single table in Parquet/CSV. The built-in **Dataset viewer** may stay disabled for the default split; that is expected. Download or clone the repo files, or browse them under **Files and versions**.

## Directory Structure

Both dataset variants follow the same structure:

```text
<dataset_root>/
├── 1_domain/
├── 2_domain/
├── 3_domain/
└── 4_domain/
```

Each JSON file contains a list of scenarios. A scenario includes:
- metadata (`scenario_id`, `is_cross_domain`, `difficulty_pattern`, etc.)
- a `turns` list
- each turn has `prompt`, `answer`, `task_type`, and optional metadata fields

Both splits include root-level metadata files:
- `sampling_stats.json`
- `detailed_report.json`

These files are informational and are not required for evaluation.

## Task Types

Typical `task_type` values:
- `factual`
- `multiple_choice`
- `reasoning`
- `code`

## Recommended Usage

- Use `small_dataset` for:
  - model integration checks
  - evaluation pipeline validation
  - quick comparison runs
- Use `full_dataset` for:
  - final benchmark reporting
  - large-scale model comparison

## Links

- **Code and evaluation (GitHub):** [https://github.com/GongZhiren/XDomainBench](https://github.com/GongZhiren/XDomainBench)
- **Project website:** [https://gongzhiren.github.io/XDomainBench-website/](https://gongzhiren.github.io/XDomainBench-website/)
- **Paper (OpenReview):** [https://openreview.net/forum?id=U8x5SYtT5b](https://openreview.net/forum?id=U8x5SYtT5b)

## Citation

If you use this benchmark, please cite:

```bibtex
@inproceedings{gong2026xdomainbench,
  title     = {{XD}omainBench: Diagnosing Reasoning Collapse in High-Dimensional Scientific Knowledge Composition},
  author    = {Gong, Zhiren and Wu, Tiantong and Zhang, Jiaming and Zhang, Fuyao and Wang, Che and Hao, Yurong and Hou, Yikun and Foo, Ping and Zhao, Yilei and Huang, Fei and Yuen, Chau and Lim, Wei Yang Bryan},
  booktitle = {Forty-third International Conference on Machine Learning},
  year      = {2026},
  url       = {https://openreview.net/forum?id=U8x5SYtT5b}
}
```

## Notes

- `answer` may be a single string or a list of acceptable answers.
- Evaluation scripts should support both formats.
