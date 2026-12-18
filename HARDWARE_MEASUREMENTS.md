# Hardware measurement guide

This page describes the saved ESP32-S3 experiment and the order needed to repeat it. The complete assignment instructions are in [`reference/INSTRUCTOR_README.md`](reference/INSTRUCTOR_README.md); this guide focuses on the project's host scripts and evidence files.

## Repeating the four-model measurements

Use the project's Python environment and connect the ESP32-S3 over its working serial interface. Check the available port with `board_link.py ports`. For each saved model, export its header, upload the sketch, and run the host measurement script. `measure_models.py` automates those steps and defaults to two trials per model:

```powershell
python measure_models.py --port COM6 --repeats 2
```

The script writes a timestamped directory under `results/`, retaining a workflow record, build and upload logs, exported headers, and a copy of each trial's JSON results. The root `results_float.json`, `results_ptq8.json`, `results_ptq2.json`, and `results_qat2.json` are the second recorded trials used by the report. Do not regenerate models between model measurements if you intend to compare them against these results.

For a single already-uploaded model, the underlying runner is:

```powershell
python run_on_board.py --team 4 --port COM6
```

It reads the board's `INFO`, streams the 120 held-out windows using supported kernels, then benchmarks each supported placement and kernel. Defaults are 200 warm iterations and 100 cold iterations. A cold iteration first reads a 256 KB PSRAM buffer to evict cached data; it is an eviction procedure, not a hardware cache-miss counter.

## Interpreting the records

- `accuracy` and `answers` are reported per kernel. Compare answer arrays to see disagreements; equal overall accuracy does not mean the kernels predict the same windows.
- `bench` rows include placement (`flash`, `sram`, `psram`), kernel, warm/cold flag, and average/minimum/maximum inference time in microseconds.
- `place_errors` records allocations that did not succeed. A model that fails to fit a placement can still be measured in another placement.
- `info` records the model identity, memory sizes, supported kernels, clock, and memory availability reported by the board.
- `results/hardware_summary.json` is derived summary data. The timestamped trial JSON files are the underlying evidence.

The saved Team 4 comparison recommends PTQ8 in SRAM with SIMD. The quantised model uses 41,048 parameter bytes, and its best reported warm inference is 763.04 microseconds. The float model uses 162,968 parameter bytes. PTQ2 and QAT2 have the same stored size as PTQ8 because weights are not bit-packed.

## Guided PTQ2/QAT2 demo

`recording_demo.py --check` checks cached firmware files against the local manifest without connecting to hardware. `recording_demo.py --prepare` uploads PTQ2 and confirms its identity. Running `recording_demo.py` then guides the PTQ2 run, QAT2 upload, and QAT2 run. The helper stores new demo evidence under `results/video_demo_runs/`; these rehearsal records are separate from the four report result files. Screen and camera recording are external and are not produced by the script.

The firmware cache is under ignored `build/firmware/`. A fresh clone must build matching firmware and update the manifest before the local file check can pass. The board settings and known serial-driver history are recorded in the README and result logs; use the current port shown by `board_link.py ports` rather than assuming a port number is permanent.
