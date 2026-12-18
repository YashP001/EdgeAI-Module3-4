# Repository map

This page describes how the tracked files fit together. Assignment requirements and the detailed experiment are in [the instructor brief](reference/INSTRUCTOR_README.md); this is a navigation aid.

## From generated motion to a board prediction

1. [`team_motion.py`](team_motion.py) deterministically generates labeled 100-by-6 int16 windows for a team number. `train_list()` and `test_list()` define separate, fixed training and held-out sets.
2. [`doorbell_gesture.ipynb`](doorbell_gesture.ipynb) normalizes the data, trains the float MLP, implements PTQ and QAT, and compares predictions. The notebook includes the executed outputs.
3. The notebook saves `model_*.npz`. [`export_model.py`](export_model.py) validates a selected archive and writes its arrays and quantisation metadata to `doorbell_gesture/model.h`.
4. [`doorbell_gesture/mlp.h`](doorbell_gesture/mlp.h) evaluates that model. [`doorbell_gesture/doorbell_gesture.ino`](doorbell_gesture/doorbell_gesture.ino) exposes it through text commands and a framed window-streaming protocol.
5. [`board_link.py`](board_link.py) implements the host-side serial protocol. [`run_on_board.py`](run_on_board.py) sends the held-out windows and records accuracy and timing results.

## Supporting scripts

| File | Role |
|---|---|
| `prepare_notebook.py` | Rebuild the working notebook from the preserved instructor notebook and fill the project TODOs. |
| `execute_notebook.py` | Run the notebook, or refresh hardware analysis from saved models and board result files without retraining. |
| `check_quantiser.py` | Check quantiser edge cases independently of the notebook's training run. |
| `audit_models.py` | Compare saved predictions and investigate the PTQ8/float difference. |
| `measure_models.py` | Export, build, upload, and repeat measurements for selected saved models. |
| `summarise_hardware.py` | Rebuild a compact summary from retained hardware results. |
| `recording_demo.py` | Guide a PTQ2 then QAT2 demo and save its results separately from the report measurements. |
| `build_report.py` | Generate the PDF report from saved results, notebook material, and figures. |

## Evidence and references

- `model_*.npz`: trained model archives.
- `results/training.json`: notebook training and quantisation summary.
- `results_*.json`: board results for the four reported models.
- `results/hardware_20261202_195951/`: repeated measurement logs, exported headers, and workflow record.
- `results/model_audit.json` and `results/hardware_summary.json`: prediction audit and hardware summary.
- `reference/`: instructor originals and hashes, kept separate from the working files.
- `output/pdf/`: generated report and report-specific figure.

`build/`, the Python virtual environment, notebook checkpoints, and captured video files are ignored by Git. The demo helper therefore requires cached firmware to be built locally before its file-manifest check can pass on a fresh clone.
