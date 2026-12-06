# Assistance and predictions - Team 4

## Before training and board timing (2 December 2026)

The assistant read the full instructor README and notebook and implemented the TODOs. The original notebook, sketch, demo header, transport, exporter and runner are preserved in reference/. team_motion.py and TEAMS.csv are unchanged. All 600 training and 120 held-out windows will be retained; calibration and normalisation use training data only.

Prediction before measuring PTQ: 8-bit PTQ should preserve almost all float predictions; reducing weights to 2 bits leaves only -1, 0 and 1 and is likely to reduce accuracy. QAT should recover some of the loss, but recovery at every bit width is not guaranteed. No result has been measured at the time of this prediction.

Prediction before inspecting Tasks 7-8 results: SRAM should be fastest or competitive because it avoids external-memory cache misses. Warm flash and PSRAM may be competitive when reused weights fit in cache. Cold external placements should cost more. The float model's roughly 160 KB of parameters may stress contiguous SRAM allocation. ESP-NN SIMD should outperform the plain loop; portable ANSI alone may not give the same speed-up. Exact timings, fit and prediction disagreements must be measured, not assumed.

The template calls inference integer-only, but mlp.h explicitly converts int32 accumulators to float32 for hidden-layer rescaling. Our NumPy implementation matches that supplied runtime; we will describe this limitation rather than claim a fully fixed-point kernel. ESP-NN supplies the integer multiplier/shift alternative.

Team members must review and explain the functions themselves. No new personal contribution claims, video, hardware measurements or submission are claimed in this log.

## Observations after the first training runs

Float: 110/120. PTQ at 8/6/4/3/2 bits: 111/111/113/106/46 correct. QAT: 113/113/113/110/75 correct. The first forecast was broadly right, but QAT did not fully recover float accuracy at 2 bits. Lower precision did not monotonically lower held-out accuracy: 4-bit PTQ scored higher than float on this finite test set. We did not tune against the test set to force a desired curve.

8-bit PTQ agrees with float on 119/120 predictions, not all 120. The changed window is index 9, a true wave. Float chooses circle over wave by only 0.028019 logit units; quantisation changes the answer to wave, increasing accuracy by one window. The per-tensor reconstruction error stayed within half a quantisation step. Results/model_audit.json records the actual scores and tests; the board comparison remains pending. We do not claim the README's agreement instruction proves every argmax must remain identical under rounding.

The notebook was executed again with outputs to check reproducibility before any board measurements. All four saved model hashes were identical between the two training runs.

Inspecting the installed ESP32-S3 qio_opi sdkconfig.h found a 32 KB data cache. The int8 parameters occupy 41048 bytes (including int32 biases), so our initial cache-residency explanation needs qualification: the full model does not fit. This was found before measuring hardware timings.

The demo sketch compiled successfully with Arduino ESP32 3.3.5, native hardware CDC, OPI PSRAM and 16 MB flash. The first upload attempt on COM5 failed with Windows error 31 (device not functioning), before any upload began. A manual BOOT/RESET recovery was requested. No inference measurements have been invented to fill this gap.

The template's Task 9 packed-size shortcut scales all parameters to the weight bit width, although biases remain int32. We corrected this theoretical estimate to packed weight bytes plus four bytes per bias (10568 bytes for 2-bit weights, before metadata/alignment). The actual byte-per-weight implementation remains 41048 bytes for all three quantised models; no bit packing or speed-up is claimed from that estimate.

Native USB upload still failed after BOOT/RESET. The team had one cable and moved it to COM/UART. We added Serial0 with a 4096-byte RX buffer and separate command accumulators to the sketch; inference code in mlp.h is unchanged. UART upload verification passed, INFO reported model=demo and 8 MB PSRAM, and the full demo run_on_board.py completed. Demo results are a connection check only, not any of the four submitted model results.

The transport extension avoids assigning serial timeout around text commands. Repeated finite reads implement long command deadlines without reapplying Windows device settings, based on the real SAVE failure in Assignment 2. A mock check covered delayed/partial replies, a missing reply and no serial-setting assignments. This does not claim to fix the native USB driver's error 31.

## Final hardware observations (2 December)

All four trained models completed two measured trials. Every saved model matched board C on 120/120 predictions. All models fitted in SRAM and PSRAM, so the forecast that float might fail allocation did not occur. Placement mattered strongly even for warm runs, while cold/warm differences were small. The report explains why models larger than the installed cache can already stream external weights during repeated inference, and does not claim cache counters were measured.

PTQ8 SRAM+SIMD measured 763.04 us versus 3271.41 us for C, a 4.29x speed-up. ANSI was also faster than C (2248.24 us). The forecast that vectorisation would help was correct, but the portable implementation also contributed. PTQ8 had no class disagreements between kernels. PTQ2 changed eight predictions without changing its total correct count. QAT2 changed fourteen predictions and dropped from 75/120 C to 72/120 ESP-NN. This qualifies any suggestion that kernel changes affect speed only.

The team asked for an equal responsibility split. Priyanshi reviews data/plots/report; Swayam quantisation/PTQ; Yash Bhalotia QAT/export; Yash Purwar board/hardware evidence. These are agreed review responsibilities rather than fabricated completed personal work. The team must review and explain the assistant-prepared code and report. Video, Drive sharing and form submission remain human tasks and have not been claimed complete.

## Video preparation and rehearsal

The first recording helper preparation failed before flash writing: esptool received no serial data on COM6. The assistant's follow-up read also hit Windows error 31. The team closed serial applications, reconnected UART to another laptop USB socket and performed BOOT/RESET. The next preparation uploaded and verified PTQ2 successfully. These actions were combined, so we do not claim to have isolated the cable, driver or boot-mode cause.

The assistant then ran a complete hardware rehearsal of recording_demo.py, automatically advancing its pause prompts without claiming a camera recording: PTQ2 INFO/run, QAT2 upload/INFO/run all passed. Actual new results are under results/video_demo_runs/20261202_213927/. SHA-256 checks confirmed the report's root result files were unchanged. PTQ2 was uploaded again afterwards, and INFO confirmed PTQ2 READY. A real team video and Drive playback check still remain pending.

## 6 December - port reopening during the demo

The team reported successful PTQ2 INFO followed by Windows error 31 when the child measurement process reopened COM6. On inspection COM6 responded again. The assistant extracted the existing experiment body into `run_on_board.run_measurements(board, ...)` and changed the recording helper to share its open connection between INFO, the presenter pause and the test. It closes that connection before upload, then opens one connection for QAT2 INFO and testing. All window generation, kernels, placements and 200/100 benchmark counts remain the same; the original CLI still calls this function and now closes its connection explicitly. The instructor runner is preserved in reference/run_on_board_original.py.

Two unit tests check the original experiments' 120-window/18-benchmark structure and the demo connection lifecycle, including closure before upload and on completion. These tests use fixtures in temporary directories, not recorded measurement artifacts. A full real-board rehearsal then passed under results/video_demo_runs/20261206_164424/ with both models, and protected root result-file hashes were unchanged. This removes an unnecessary port reopen; it is not proof that every intermittent USB/driver issue has been eliminated. No real team video is claimed.

## Recurring initial-open failure (6 December)

The team next encountered Windows error 31 at the initial port open, before any model test. The assistant acknowledged that the shared-connection change had not repaired the underlying intermittent connection. Its own follow-up could open COM6 but got no PING reply, including with DTR/RTS disabled; a UART reset pulse produced no readable 115200-baud boot output. These observations do not isolate a single hardware or driver cause.

The installed WCH CH343 driver was 2.1.2025.7. An official WCH GitHub download contained 2.1.2025.08, supporting the device's VID/PID, with a valid Microsoft Windows Hardware Compatibility Publisher catalog signature. The package and a hash-checking update script were prepared outside this repo; the script backs up the installed driver first. Installation requires an administrator, so it was requested from the team. At this log entry the update has not yet been verified or claimed successful.

The helper also moved its initial connection check before SESSION READY, so a failure is detected before the team starts recording. A third unit test verifies that an initial-open failure never presents the recording prompt or marks a run passed. No failed attempt is treated as a usable video.

## Driver update verification (6 December)

The team ran the prepared script in an administrator PowerShell. PnPUtil backed up oem108.inf, installed the official package as oem12.inf and reported installation on the board device. The first Win32_PnPSignedDriver query still returned old metadata; direct present-device properties confirmed active version 2.1.2025.8 and oem12.inf. Windows reassigned the board from COM6 to COM5. We corrected the port used for tests instead of treating the missing COM6 as another device failure.

All eight consecutive open/PING/INFO/close cycles passed on COM5. The complete real PTQ2/QAT2 rehearsal passed under results/video_demo_runs/20261206_165346/, including the QAT2 upload. PTQ2 was then uploaded and verified again for recording. After another 30-second idle period, three more connections and INFO checks passed. The report's original result-file hashes remained unchanged. This is evidence of successful finite tests after the update, not proof that every future USB issue is impossible.

The video helper now auto-detects a single CH343 board when --port is omitted; explicit ports are respected and ambiguous detection fails clearly. A fourth unit test covers these cases. No student screen/camera video, sharing check or form submission has been fabricated.

## Communication reset after further failed takes (6 December)

The team reported further errors despite the driver update. Saved attempts included INFO/PING timeouts and a serial write timeout after successful PTQ2 identification, so the driver update is not claimed to have eliminated the intermittent problem. The assistant checked for leftover gesture-demo processes, reloaded and verified PTQ2, then held the same open connection idle for 55 seconds. INFO and PING after that pause both passed; evidence is in results/reset_session_idle_probe.json.

The helper now records its current phase before each pause, model run and upload, retaining the phase and traceback on failure. A clean interactive PowerShell demo was opened for the team and its saved phase confirmed waiting_for_recording with PTQ2 on COM5. This is a ready live session, not a completed video. The original models, report and measured result files were preserved. No claim is made that a finite successful probe proves every later USB interaction will succeed.
