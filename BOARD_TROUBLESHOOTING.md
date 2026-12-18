# Board troubleshooting quick reference

Use this as a short index to the setup history in [`README.md`](README.md) and the full assignment guidance in [`reference/INSTRUCTOR_README.md`](reference/INSTRUCTOR_README.md). The recorded fixes below are specific to the Team 4 setup and do not guarantee the same cause on another machine.

| Symptom | First checks |
|---|---|
| No `PONG` | Check `board_link.py ports`, confirm the sketch is uploaded, and select the current board port. A charge-only cable can prevent serial communication. |
| Windows error 31 opening a port | Close other serial tools and reconnect the board. The Team 4 logs record intermittent CH343 failures; after updating the driver, the port changed from COM6 to COM5. Discover the current port instead of assuming a fixed number. |
| Upload reports no serial data | Close serial applications, reconnect the UART cable, enter download mode with BOOT while pressing and releasing RESET/EN, then release BOOT and retry. This combined procedure succeeded in the recorded setup; the cause was not isolated. |
| `INFO` reports the wrong model | Export the intended archive, rebuild and upload the sketch, reconnect, then check `INFO` before measuring. `model.h` is regenerated in place by the exporter. |
| SRAM or PSRAM placement fails | Keep the returned allocation error and free-block values as evidence. Try another placement; the assignment treats a failed allocation as a result to analyze. |
| Cold benchmark says PSRAM is required | Check that the board was built with OPI PSRAM enabled and that the hardware reports PSRAM in `INFO`. |
| Demo `--check` fails on a fresh clone | The check validates ignored local firmware under `build/firmware/`. Build matching firmware and refresh `results/video_firmware_manifest.json` before using the demo helper. |

If a connection failure occurs, preserve its output and phase record under the demo run directory. A later successful probe does not retroactively make the failed attempt a successful measurement or a completed video.
