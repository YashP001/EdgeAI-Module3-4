# Saved model archive format

The `.npz` files are the handoff between notebook training and firmware export. They are loaded with NumPy by [`export_model.py`](export_model.py); the archive arrays are not a complete runnable model without the exporter and C runtime.

## Shared fields

Every archive stores `kind`, `name`, `mu`, and `sd`. `kind` is `float` or `int8`; `mu` and `sd` contain six float32 channel values used to normalize incoming sensor readings. Layer weights use `(outputs, inputs)` order, matching PyTorch linear layers.

## Float archives

Each layer `i` stores `W{i}` and `b{i}` as float arrays. The current network has three layers: 600→64, 64→32, and 32→6.

## Quantised archives

Quantised archives also store the logical weight `bits`. Every layer has:

| Field | Meaning |
|---|---|
| `Wq{i}` | Symmetric quantised weights, int8 container, shape `(outputs, inputs)`. |
| `bq{i}` | Quantised bias, integer array with one value per output. |
| `w_scale{i}` | Real-value scale for the weights in this layer. |
| `in_scale{i}` | Real-value scale for activations entering this layer. |

Bias values represent units of `in_scale{i} * w_scale{i}`. `export_model.py` checks layer dimensions, bit ranges, array types, bias range, and positive scales before writing the generated header. Quantised weights are not packed: each occupies one byte in the archive and exported C array, regardless of the logical bit width.

## Generated header lifecycle

`doorbell_gesture/model.h` is generated from the selected archive. Export the intended model immediately before building and uploading the sketch, then use the board's `INFO` command to confirm the uploaded model name. The header in the repository reflects whichever model was last exported; it is not a multi-model registry. Historical headers for the measurement runs are retained under `results/hardware_20261202_195951/`.
