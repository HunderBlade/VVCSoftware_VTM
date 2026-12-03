# B1 - repeated multi-frame timing (mean +/- std over repetitions)

| Sequence | QP22 | QP27 | QP32 | QP37 | Mean over QP (per-rep, mean +/- std) | BD-Rate % | BD-PSNR dB | reps |
|---|---|---|---|---|---|---|---|---|
| BQMall | 8.77 +/- 4.79 (n=5) | 9.61 +/- 1.76 (n=5) | 9.46 +/- 0.48 (n=5) | 9.48 +/- 0.27 (n=5) | 9.33 +/- 1.22 | +0.74 | -0.042 | 5 |
| BQSquare | 6.76 +/- 0.40 (n=5) | 8.62 +/- 0.09 (n=5) | 10.52 +/- 2.12 (n=5) | 6.08 +/- 0.10 (n=5) | 8.00 +/- 0.45 | +1.79 | -0.155 | 5 |
| BasketballDrill | 5.34 +/- 2.81 (n=5) | 7.11 +/- 1.66 (n=5) | 12.23 +/- 0.99 (n=5) | 14.01 +/- 0.43 (n=5) | 9.67 +/- 0.94 | +1.33 | -0.063 | 5 |
| Cactus | 10.71 +/- 1.44 (n=5) | 11.50 +/- 2.06 (n=5) | 11.41 +/- 1.41 (n=5) | 10.88 +/- 2.20 (n=5) | 11.13 +/- 0.61 | +0.62 | -0.022 | 5 |
| FourPeople | 11.13 +/- 0.77 (n=5) | 10.24 +/- 1.38 (n=5) | 9.65 +/- 0.66 (n=5) | 8.40 +/- 0.34 (n=5) | 9.86 +/- 0.23 | +0.78 | -0.043 | 5 |
| Traffic | 9.77 +/- 0.75 (n=5) | 9.96 +/- 1.14 (n=5) | 10.46 +/- 0.59 (n=5) | 10.55 +/- 1.97 (n=5) | 10.19 +/- 0.53 | +0.64 | -0.033 | 5 |

**Overall (mean over 6 sequences, per repetition, 5 complete reps): 9.69% +/- 0.48**  (reps: 10.07, 9.31, 10.05, 9.05, 9.98)

dT = (T_anchor - T_fast) / T_anchor, [user] CPU time, one pinned core, Anchor/Fast interleaved (order alternates by rep). Note: BQSquare QP37 reflects clean single-worker pinned-core recheck (job 250841).
