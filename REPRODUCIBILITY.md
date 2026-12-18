# Reproducing the saved work

This repository includes executed notebook outputs, model archives, board JSON results, and retained logs so the report can be checked without immediately rerunning the full workflow.

## Data and training

`team_motion.py` derives deterministic random generators from the team number and each window key. The fixed train/test lists are separate, and normalization and activation calibration use training examples only. The notebook's `TEAM` setting selects which generated data is used. The checked-in Team 4 models and measurements all use team 4.

`prepare_notebook.py` reconstructs the working notebook from `reference/doorbell_gesture_original.ipynb` and inserts the project implementations. It is a preparation step, not a way to preserve notebook outputs: use it only when intentionally rebuilding the notebook. The executed working notebook and `.npz` archives are already present.

The repo records hashes from repeated Team 4 training in `results/first_model_hashes.json`; `audit_models.py` compares current archives against those hashes. Treat saved archives as the source for the measured board results. If weights or preprocessing change after measurement, the existing board measurements no longer describe those new models.

## Notebook execution modes

`execute_notebook.py` supports three modes:

- Default: execute the training/export portion and write training results.
- `--full`: execute all notebook cells, including hardware-result analysis.
- `--analysis-only`: rebuild the hardware analysis using saved model archives and existing `results_<model>.json` files, without retraining.

The analysis-only mode expects all four root model result files to exist. A board run writes its active model's result file, so archive the prior result before intentionally replacing it.

## Hardware repeatability

The board workflow keeps every trial in a timestamped directory with logs and exported headers. The root JSON files used by the report are the second trial of each model; they should not be silently replaced by a later run if the goal is to preserve report provenance. The hardware summary and PDF are derived outputs and can be rebuilt from their sources, but doing so may update files and figures.
