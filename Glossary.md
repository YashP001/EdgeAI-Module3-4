Glossary: Edge AI Terms Used in This Project

A plain-language guide to the terms that appear in this repository's notebook, code and results. It is meant for anyone reading the project for the first time, including reviewers and teammates preparing for the viva.

The problem

Edge AI
Running an AI model directly on a small device (here, an ESP32-S3 chip) instead of sending data to a server. The benefits are speed, privacy and the ability to work without internet.

Gesture recognition
Deciding which hand movement was made from sensor readings. Our model chooses between six classes: idle, wave, circle, shake, knock and tilt.

Window
One gesture example: 100 time steps × 6 sensor channels = 600 numbers. This is the model's input.

Training / test (held-out) set
600 windows are used to teach the model. 120 separate windows, never seen during training, are used to judge it fairly.

Normalisation (mu, sd)
Shifting and scaling each sensor channel so its values sit in a similar range. The mean (mu) and standard deviation (sd) are calculated from training data only, so the test set stays truly unseen.

The model

MLP (multi-layer perceptron)
The simplest kind of neural network: layers of numbers multiplied and added together. Ours has the shape 600 → 64 → 32 → 6: 600 inputs, two hidden layers of 64 and 32, and 6 outputs, one score per gesture.

Weights and biases (W0, b0 …)
The numbers the model learns during training. They are what gets stored on the chip.

ReLU
A rule applied after each hidden layer: negative values become 0 and positive values pass through unchanged. It lets the network learn non-straight-line patterns.

Decision margin
How far ahead the winning gesture's score is of the runner-up. A tiny margin means the model was nearly undecided, so a small change (like quantisation) can flip the answer.

Making the model smaller

Float / float32
The original model, with every weight stored as a 32-bit decimal number. It is the most precise and the largest.

Quantisation
Storing weights with fewer bits, for example 8-bit or 2-bit whole numbers instead of 32-bit decimals. The model gets smaller and faster at the cost of some precision.

int8
8-bit integers, which can hold 256 possible values (−128 to 127). This is the standard format for microcontroller AI.

Scale
The conversion factor between real decimal values and stored integers: real ≈ integer × scale.

Calibration
Running some training data through the model to find good scales before quantising.

Requantisation (REQUANT)
After a layer multiplies int8 numbers, the result is large. Requantisation scales it back down to int8 so the next layer can use it.

PTQ (post-training quantisation)
Train the model normally in float, then convert it to fewer bits. It's quick and easy, and works well at 8-bit but badly at 2-bit.

QAT (quantisation-aware training)
Train the model while pretending its weights are already low-bit, so it learns to cope with the precision loss. It takes longer, but it recovers much of the accuracy at 2-bit.

STE (straight-through estimator)
The trick that makes QAT possible. Rounding has no useful slope for learning, so during the backward pass training treats the rounding step as if it were not there and lets the gradient pass straight through.

Bit-packing
Storing several low-bit weights inside one byte, for example four 2-bit weights per byte. Our 2-bit models are not bit-packed, so they use the same memory as the 8-bit model even though they carry less information.

The hardware

ESP32-S3
The microcontroller used in this project. It runs at 240 MHz and has vector (SIMD) instructions that speed up AI maths.

Flash
Permanent storage where the program and model live. It keeps data with the power off, but reading from it is slow.

SRAM
Fast on-chip working memory. It is small (a few hundred KB) but the quickest place to keep the model.

PSRAM
Extra external RAM (8 MB on our board). It is much larger than SRAM but slower to access.

Placement
Where the model's weights are kept while it runs: flash, SRAM or PSRAM. Placement changed inference time noticeably in our measurements.

Cache
A small, very fast memory that keeps recently used data close to the processor.

Warm vs cold run
In a warm run the cache already holds the model's data, so it's fast. In a cold run the cache is emptied first, so the data must be fetched again from slower memory. Cold runs show the worst case.

Kernel
The piece of code that does the layer maths. We compared three:

• c: our own plain C loop
• ansi: Espressif's ESP-NN library in portable C
• simd: ESP-NN using the S3's vector instructions

SIMD (single instruction, multiple data)
A processor feature that does the same operation on several numbers at once, for example multiplying many int8 values in one step. This is why the simd kernel was fastest.

ESP-NN
Espressif's optimised neural-network library for its chips. It ships with the ESP32 Arduino core and only works with int8 layers.

Inference time (µs)
How long the board takes to classify one gesture, measured in microseconds (1 ms = 1000 µs).

Tools and checks

.npz file
A NumPy archive holding the model's weights. We have one per model: float, ptq8, ptq2 and qat2.

model.h
The C header produced by export_model.py. It carries a model's weights into the Arduino sketch.

Python–C agreement
Checking that the board's predictions match Python's for every test window. All four models matched on 120/120.

UART / serial / COM port
The USB cable link used to upload firmware and send commands (such as INFO or BENCH) between the laptop and the board.
