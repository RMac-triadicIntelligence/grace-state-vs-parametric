# Included quick run

Generated during repository assembly on 2026-09-02. This is the reduced quick workflow, with the original deterministic arms and plotting settings.

- Seed: `20260808`.
- Basin scan: 3 × 3 starting points at each of three `k` values, horizon 50, step 0.05.
- Noise trials: 4 runs per arm and noise level, horizon 25, step 0.01.
- Original full P1–P4 verdict: not evaluated.

## Sampled threshold visits

Counts are hits out of four runs at each noise level. A hit means any visit to the threshold region within the tested horizon.

| Noise | P1: closed → open, k=0.5 | P2: closed → open, k=2.0 | P3: open → closed, k=0.5 | P4: open → closed, k=0.2 |
| --- | --- | --- | --- | --- |
| 0.01 | 0/4 | 0/4 | 0/4 | 0/4 |
| 0.03 | 0/4 | 0/4 | 0/4 | 0/4 |
| 0.05 | 2/4 | 0/4 | 0/4 | 0/4 |
| 0.10 | 4/4 | 0/4 | 0/4 | 0/4 |

These short-run counts do not establish impossible transitions or irreversibility. P3 had no observed returns in this sample; the original longer protocol was not run.

## Deterministic endpoints

| Arm | Final r | Final i | Threshold classification |
| --- | ---: | ---: | --- |
| A0 original, alpha=0, no intervention | 0.000000000 | 0.000000000 | closed |
| A  control, no intervention | 0.050047771 | 0.050047771 | closed |
| B  STATE grace (r += 0.5) | 0.981052608 | 0.981052608 | open |
| C  PARAMETRIC grace (k 0.5 -> 0.2) | 0.981371241 | 0.981371241 | open |
| D  PARAMETRIC grace (k 2.0 -> 0.2) | 0.981371241 | 0.981371241 | open |

The tiny positive A0 coordinates round to zero at the displayed precision; full values are in JSON.

![Original deterministic comparison](grace_state_vs_parametric.png)

Files: [results.json](results.json), [crossing_rates.csv](crossing_rates.csv), [console.txt](console.txt).

See [interpretation boundaries](../../docs/INTERPRETATION.md) and the [validation record](../../validation/README.md).
