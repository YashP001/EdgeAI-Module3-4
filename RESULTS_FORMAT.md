# Measurement result files

`run_on_board.py` writes one JSON result per model. Root `results_<model>.json` files are the second hardware trial used by the report. Each file contains:

| Field | Contents |
|---|---|
| `team`, `model` | Team number and model name reported by the board. |
| `info` | Board-reported model, kernel support, dimensions, memory, placement, and clock information. |
| `accuracy` | Held-out accuracy for each supported kernel, as a fraction from 0 to 1. |
| `answers` | Predicted class indices in the fixed `test_list(team)` order. Compare these arrays to measure per-window kernel agreement. |
| `scores` | Plain-C output scores for streamed windows, rounded by the runner. |
| `bench` | Timing rows for supported placement/kernel/warm-cold combinations. Times are microseconds per inference. |
| `place_errors` | Allocation or placement failures reported by the board. |

The `accuracy` fraction is computed against labels built from the same held-out window ordering. Class indices use `idle, wave, circle, shake, knock, tilt`, in that order. A fraction rounded to four decimal places may not multiply back to the exact integer count; use `answers` or the report's correct-count summaries when exact counts matter.

`results/hardware_summary.json` combines selected measurements and cross-trial comparisons. The per-trial JSON files under `results/hardware_20261202_195951/` remain the underlying evidence. Video rehearsal results under `results/video_demo_runs/` have the same basic result structure but are separate from the report measurements.
