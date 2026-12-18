ESP32-S3 Benchmark Results – Full Breakdown

The README reports only the headline result. This file sets out every hardware measurement for all four models, every memory placement and every kernel, in readable tables, along with what the numbers show.

Source data: results/hardware_summary.json (second trial from results/hardware_20261202_195951/). All times are average microseconds (µs) per inference at 240 MHz. "Warm" means the cache was already full; "cold" means the cache was emptied before each run.

1. Model size and accuracy

Model	Weight bytes	Accuracy (c kernel)	Accuracy (ESP-NN ansi / simd)
float	162,968	91.67%	n/a (ESP-NN is int8-only)
ptq8	41,048	92.50%	92.50%
ptq2	41,048	38.33%	38.33%
qat2	41,048	62.50%	60.00%

The int8 models are about 4× smaller than float. The 2-bit models are no smaller than 8-bit because their weights are not bit-packed.

2. Full timing table (warm runs)

Model	Placement	c	ansi	simd
float	flash	6,465.16	–	–
float	SRAM	2,241.52	–	–
float	PSRAM	3,970.77	–	–
ptq8	flash	3,892.47	2,871.81	2,094.01
ptq8	SRAM	3,271.41	2,248.24	763.04
ptq8	PSRAM	3,712.38	2,690.35	1,259.10
ptq2	flash	3,891.53	2,871.80	2,093.97
ptq2	SRAM	3,270.53	2,248.30	763.09
ptq2	PSRAM	3,711.54	2,690.30	1,259.08
qat2	flash	3,891.82	2,871.82	2,094.05
qat2	SRAM	3,270.80	2,248.24	763.04
qat2	PSRAM	3,711.78	2,690.34	1,259.10

3. Warm vs cold (ptq8, SRAM)

Kernel	Warm	Cold	Difference
c	3,271.41	3,274.68	+3.27 µs
ansi	2,248.24	2,250.90	+2.66 µs
simd	763.04	765.44	+2.40 µs

The pattern is the same for every model and placement: cold runs cost only 2–5 µs extra.

4. What the numbers show

1. The best setup is about 8.5× faster than the worst.
Float in flash takes 6,465 µs; ptq8 in SRAM with SIMD takes 763 µs. That's roughly 1,300 gestures per second.

2. SIMD is the biggest single speed-up.
For ptq8 in SRAM, SIMD is 4.3× faster than the plain C loop (3,271 → 763 µs) and 2.9× faster than ESP-NN's portable ansi version.

3. Placement matters, and SRAM wins.
With SIMD, ptq8 runs at 763 µs in SRAM, 1,259 µs in PSRAM (1.65× slower) and 2,094 µs in flash (2.7× slower). The faster the maths, the more memory speed becomes the bottleneck.

4. Quantisation alone does not make the plain C loop much faster.
Float in SRAM (2,241 µs) is actually faster than ptq8 in SRAM with the c kernel (3,271 µs). Our int8 C loop does extra rescaling work at every layer. The speed gain from int8 only appears with optimised kernels (simd).

5. Speed doesn't depend on bit width here.
ptq8, ptq2 and qat2 run at the same speed, within 0.1 µs. They are all stored and computed as int8, so 2-bit weights save neither time nor memory without bit-packing.

6. Cold-cache cost is negligible for this model.
Cold runs are only 2–5 µs slower, under 0.5%. The model is small enough that refilling the cache barely registers.

7. Results are highly repeatable.
The two hardware trials differ by at most 0.003% (repeat_max_absolute_percent in the summary).

8. At 2-bit, ESP-NN does not exactly match our reference. (Not mentioned in the README.)
Our plain C kernel matches Python on 120/120 windows for every model. ESP-NN, however, agrees with it on only 112/120 windows for ptq2 and 106/120 for qat2, and qat2's accuracy drops from 62.5% to 60.0%. For ptq8, all kernels agree on 120/120. A likely cause is ESP-NN's own rounding and requantisation differing slightly from ours. With 2-bit weights, many predictions have small decision margins, so tiny rounding differences can flip them.

5. Recommendation (supported by the numbers above)

Ship ptq8 in SRAM with the simd kernel:

• highest accuracy (92.5%)
• 4× smaller than float (41 KB)
• fastest measured time (763 µs)
• identical predictions across all three kernels
