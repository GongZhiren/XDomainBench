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

## Notes

- `answer` may be a single string or a list of acceptable answers.
- Evaluation scripts should support both formats.
