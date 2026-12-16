# Team 4 - The Doorbell That Reads Your Hand

This is our combined Assignments 3 and 4 project, separate from Assignments 1 and 2. The instructor's complete instructions are preserved in [reference/INSTRUCTOR_README.md](reference/INSTRUCTOR_README.md).

Public repository: [YashP001/EdgeAI-Module3-4](https://github.com/YashP001/EdgeAI-Module3-4).

Team 4 member: Swayam Goyal.

## What is ready

- Python 3.12 environment in .venv; CPU PyTorch and a local Jupyter kernel named edgeai34.
- Team 4 selected in doorbell_gesture.ipynb; Tasks 1-5 and the four model exports executed with notebook outputs.
- All 600 training and 120 test windows retained. Normalisation and calibration use training data only.
- Four files: model_float.npz, model_ptq8.npz, model_ptq2.npz and model_qat2.npz.
- gestures.png and ptq_vs_qat.png; measured numbers in results/training.json.
- Independent quantiser edge-case checks and an audit of the one 8-bit/float disagreement. Two training runs produced identical model hashes.

| Model | Held-out correct | Accuracy |
|---|---:|---:|
| float | 110/120 | 91.67% |
| ptq8 | 111/120 | 92.50% |
| ptq2 | 46/120 | 38.33% |
| qat2 | 75/120 | 62.50% |

8-bit PTQ and float agree on 119/120 predictions. The changed example has a very small float decision margin and becomes correctly classified after quantisation; see results/model_audit.json. Separately, every saved model matches the board's plain C predictions on all 120 windows.

## Local commands

```powershell
cd E:\Edgeainew\Assignment3_4\edge_ai_assignment3_4
.\.venv\Scripts\python.exe check_quantiser.py
.\.venv\Scripts\python.exe board_link.py ports
```

Native USB COM5 failed with Windows error 31 even after BOOT/RESET. We added a UART fallback to the sketch and used one cable on COM/UART, COM6. The full demo check passed, followed by two complete board runs for every trained model. USB CDC On Boot stays enabled, OPI PSRAM is enabled and flash size is 16 MB. mlp.h is unchanged.

After the demo test, export/upload each of the four models and run:

```powershell
.\.venv\Scripts\python.exe export_model.py model_ptq8.npz
# Upload the sketch after exporting; repeat for float, ptq2 and qat2.
.\.venv\Scripts\python.exe run_on_board.py --team 4 --port COM6
```

Replace COM6 if Windows assigns another port. Repeat timings and retain both runs. Do not rerun training or regenerate models after hardware measurements unless all four models are measured again. To refresh the notebook's hardware analysis without training, use `.\.venv\Scripts\python.exe execute_notebook.py --analysis-only`.

## Hardware result

All four models matched Python on 120/120 predictions using the plain C kernel. Every model fitted in SRAM and PSRAM. The recommended version is ptq8 in SRAM with SIMD: 92.5% accuracy, 41048 parameter bytes and 763.04 microseconds per inference in the second trial. PTQ2 and QAT2 occupy the same number of bytes as PTQ8 because weights are not bit-packed. Full repeated evidence is in results/hardware_20261202_195951/. That measurement workflow ended with qat2, matching doorbell_gesture/model.h. Video preparation loads ptq2 first and the recording workflow finishes with qat2.

The notebook has all four required plots and outputs for Tasks 1-9. The [14-page report](output/pdf/team_04_assignments_3_4_report.pdf) includes Q1-Q13, code explanations, failures, LLM assistance and the team's agreed equal review responsibilities. Read it and explain the code yourselves before submission.

## Still required

Team review of the explanations and assigned contributions, and a 3-5 minute Drive video with all four members speaking. The video must show at least ptq2 and qat2 INFO and completed run_on_board.py runs. No video or form submission is claimed. Video link and signed-out playback verification remain pending.

For the video on this laptop, `recording_demo.py --check` validates the cached PTQ2/QAT2 firmware against `results/video_firmware_manifest.json` without accessing the board. Run `recording_demo.py --prepare` before recording to upload PTQ2, then `recording_demo.py` for the guided two-model run. Use the project's Python environment. The helper displays actual INFO and calls `run_on_board.run_measurements` for both models with the same 200 warm/100 cold experiments. It keeps one serial connection open from INFO through that model's test and closes it before uploading the next model. The standalone `run_on_board.py` command still works through the same function. New video results go under `results/video_demo_runs/`, leaving the report's four result files unchanged. A full shared-connection hardware rehearsal passed on 6 December (results/video_demo_runs/20261206_164424), including both runs and the QAT2 upload. This was a rehearsal, not a recorded video. Cached firmware lives locally under ignored `build/firmware/`; a new clone needs matching builds and an updated manifest before using this helper.

If COM6 is listed but upload reports no serial data, close serial applications, reconnect the UART cable after five seconds (try another laptop USB socket), and enter download mode with BOOT held while pressing/releasing RESET/EN, then release BOOT. This combination resolved the 2 December preparation failure; the individual cause was not isolated. Retry preparation before recording and wait for `PTQ2 READY`.

The demo now verifies the initial PTQ2 connection before displaying `SESSION READY`. Start screen/camera recording only once that prompt appears; the verified connection stays open. A later Windows error 31 recurred at initial opening despite the earlier shared-connection rehearsal, so the reopen change alone was insufficient. On 6 December the team installed the verified official WCH 2.1.2025.8 driver (previously 2.1.2025.7). Device properties confirmed the active update, and Windows reassigned the board to COM5. Eight consecutive open/PING/INFO checks and the full two-model hardware rehearsal then passed. The original report results remain unchanged.

For recording, use `.\.venv\Scripts\python.exe recording_demo.py` without `--port`: it detects the single connected CH343 board and prints its current port. Explicit `--port` remains available. The board was reloaded with PTQ2 after the driver-update rehearsal, so preparation is already complete on this laptop. Rehearsal evidence is in results/video_demo_runs/20261206_165346/. No screen/camera recording is implied by that rehearsal.

Deadline: Sunday, 13 December 2026, 11:59 PM, as stated by the instructor. The submission form has not yet been supplied.
