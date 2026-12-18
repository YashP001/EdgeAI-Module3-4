# Quantisation notes

This describes the quantisation implemented in the notebook and board runtime. The canonical code is in the TODO sections of [`doorbell_gesture.ipynb`](doorbell_gesture.ipynb); the exporter and C implementation are [`export_model.py`](export_model.py) and [`doorbell_gesture/mlp.h`](doorbell_gesture/mlp.h).

## Weight grid

For a requested bit width `b`, the notebook uses `qmax = 2**(b - 1) - 1` and a symmetric scale `s = max(abs(W)) / qmax`. A zero-valued tensor uses scale 1 to avoid division by zero. Each weight becomes `clip(floor(W / s + 0.5), -qmax, qmax)` and is stored in an int8 container. Thus 2-bit weights use only `-1, 0, +1`; lower logical precision does not reduce file or board storage in this implementation because every weight still occupies one byte.

The rounding rule is `floor(x + 0.5)`, including for negative half values. It is intentionally kept consistent across the NumPy implementation and the board's plain C path.

## Activation scales and integer accumulators

Calibration runs float activations forward over training examples and records each layer's largest absolute input. The held-out test set is not used for calibration. For an input scale `s_in`, values are rounded after division by the scale and clipped to `[-127, 127]`.

For a layer, quantised weights and activations are multiplied and accumulated in int32. The bias is represented in the same units as the dot product:

```text
bias_q = round(bias / (activation_scale * weight_scale))
```

The integer accumulator therefore approximates the real pre-activation after multiplication by `activation_scale * weight_scale`. Hidden layers are rescaled to the next layer's activation scale, clipped to `[0, 127]` for ReLU, and stored as int8. Output scores are rescaled for reporting; their ordering determines the class.

## PTQ, QAT, and runtime details

PTQ quantises a trained float model after training. QAT inserts fake quantisation in the forward pass during fine-tuning; `x + (q - x).detach()` returns quantised values while passing the identity gradient to the optimizer. Activations remain 8-bit in this project; the requested bit width applies to weights.

The board's plain C kernel uses int32 dot products but float32 for hidden-layer requantisation. The NumPy reference follows that sequence. ESP-NN's ANSI and S3 SIMD kernels instead use a fixed-point multiplier and shift for hidden-layer rescaling. These different rounding paths can alter a low-precision model's predictions. Consequently, “integer inference” in the assignment's broad sense does not mean every operation in the plain C implementation is integer arithmetic.

## Reading the saved accuracy results

All reported accuracy values use 120 held-out synthetic windows. Small non-monotonic changes across bit widths are possible on a finite test set. In the saved Team 4 results, PTQ4 scores 113/120 while float scores 110/120; this does not imply that quantisation generally improves the model. PTQ8 differs from float on one argmax, detailed in `results/model_audit.json`. Board parity is a separate check: the plain C implementation reproduces each exported model's predictions on all 120 windows.
