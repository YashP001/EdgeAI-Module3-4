# Host-to-board serial protocol

[`board_link.py`](board_link.py) implements the protocol used by the ESP32 sketch. The connection runs at 921600 baud. Text commands are newline terminated; commands include `PING`, `INFO`, `PLACE`, `KERNEL`, `BENCH`, and `STREAM`.

## Text commands

`PING` returns `PONG`. `INFO` reports the model, supported kernels, memory and board settings. `PLACE flash|sram|psram` selects where weights are read from. `KERNEL c|ansi|simd` selects the int8 layer kernel; float models only support `c`. `BENCH n=<count> cold=<0|1>` times repeated inferences using the most recent streamed window, or a generated test pattern if none has been streamed.

## Binary stream framing

`STREAM` replies with a text `READY` line, then accepts binary frames until an end frame arrives. Multi-byte values are little-endian. Each frame is:

```text
magic[2] | type[1] | sequence uint32 | payload length uint16 | payload | CRC32 uint32
```

The host-to-board magic bytes are `A5 5A`; board-to-host frames use `B5 5B`. CRC32 covers the type, sequence, length, and payload, excluding the magic bytes.

Host data frames have type `D` and contain exactly 1200 bytes: 100 samples × 6 signed int16 channels in `ax, ay, az, gx, gy, gz` order. The end frame has type `E`. Board prediction frames have type `P` and contain sequence, inference time in microseconds, predicted class index, score count, and float32 scores. The board ends the stream with a text summary frame of type `S`.

The host checks frame sequence and CRC before accepting predictions. This catches corrupted or misaligned responses; it does not establish model correctness, which is checked by comparing answer arrays with the saved Python model predictions.
