# Grace: State vs Parametric Perturbation

**Compare moving a system's state with changing the field that governs it.**

This repository packages a two-variable mutual-activation experiment. It
compares an additive intervention in `r` with a change in the Hill parameter
`k`, using deterministic trajectories, sampled basin scans, and noisy
threshold-crossing trials.

The supplied source is preserved byte-for-byte as
[`grace_state_vs_parametric.py`](grace_state_vs_parametric.py). The repository
adds a labeled quick/full runner, saved results, dependencies, focused tests,
and GitHub validation. See [START_HERE.md](START_HERE.md) for the shortest local path.

![Deterministic trajectories for control, state kick, and parameter change](examples/quick_run/grace_state_vs_parametric.png)

The figure uses the original deterministic settings and plotting function.
Its intervention labels are retained from the source. Noise-trial conclusions
need the qualifications in [INTERPRETATION.md](docs/INTERPRETATION.md).

## Run the quick example

Use **Python 3.11 or newer**; Python 3.12 is recommended for reproducing the
included run. From the repository directory:

```bash
python -m venv .venv
```

Activate the environment on macOS/Linux:

```bash
source .venv/bin/activate
```

Or in Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Then install the pinned dependencies and run:

```bash
python -m pip install -r requirements.txt
python run.py quick
```

The runner creates a new directory under `runs/`, prints progress, and saves:

| File | Contents |
| --- | --- |
| `results.json` | Mode, exact settings, source hash, seed, dependency versions, final states, and crossing counts. |
| `crossing_rates.csv` | One row per stochastic arm and noise level. |
| `grace_state_vs_parametric.png` | Original three-panel deterministic comparison. |
| `console.txt` | Captured run output. |

To choose the destination, provide a new directory:

```bash
python run.py quick --output-dir runs/my-first-run
```

Existing directories are refused. No API calls or credentials are required.
The runner selects Matplotlib's `Agg` backend for file output without a display;
see the [Matplotlib backend documentation](https://matplotlib.org/stable/users/explain/figure/backends.html).

## Quick and full modes

| Setting | Quick mode | Full mode: original settings |
| --- | --- | --- |
| `k` values in basin scan | 0.2, 0.5, 2.0 | 0.15, 0.20, 0.30, 0.40, 0.50, 0.80, 1.20, 2.00, 3.00 |
| Initial-state grid per `k` | 3 × 3 | 9 × 9 |
| Scan horizon / step | 50 / 0.05 | 400 / 0.02 |
| Noise trials per arm and level | 4 | 40 |
| Noise horizon / step | 25 / 0.01 | 300 / 0.01 |
| Noise levels | 0.01, 0.03, 0.05, 0.10 | Same |
| Deterministic arms and figure | Original settings | Original settings |
| Original P1–P4 verdict function | Not evaluated | Executed unchanged |

Quick mode checks the workflow and gives a small illustrative sample. It is
not the original statistical protocol. Its changes are limited to scan and
noise-trial settings; it does not edit the model source or thresholds.

To run the full experiment:

```bash
python run.py full --output-dir runs/full-001
```

The full scan contains **14,580,000 RK4 steps**; stochastic trials add up to
**19,200,000 Euler steps**, reduced by early hits. It can take substantially
longer than the source header's 1–3 minute estimate. The full scan and noise
protocol were **not run during repository assembly**.

Running `python grace_state_vs_parametric.py` directly also launches the full
original workflow and writes its PNG into the current directory.

## Model and interventions

The source implements

$$
\sigma(x;k)=\gamma\frac{x^n}{k^n+x^n},
$$

$$
\dot r=\alpha+\sigma(i;k)(1-r)-\beta r,\qquad
\dot i=\alpha+\sigma(r;k)(1-i)-\delta i.
$$

Defaults are `gamma=10`, `n=6`, `beta=delta=0.2`, and `alpha=0.01`.
Numerical states are clipped to `[0, 1]`. Both coordinates above `0.6` count
as open; both below `0.3` count as closed.

All deterministic arms start at `(0.2, 0.1)` and run to `t=100`. Interventions
occur at `t=25`.

| Arm | Intervention |
| --- | --- |
| A0 | No intervention, `alpha=0`, `k=0.5`. |
| A | No intervention, basal `alpha=0.01`, `k=0.5`. |
| B | Add `0.5` to `r`; keep `k=0.5`. |
| C | Change `k` from `0.5` to `0.2`. |
| D | Change `k` from `2.0` to `0.2`. |

The plot shows A, B, and D. JSON records all five arms. The stochastic arms
start separately at `(0.05, 0.05)` or `(0.98, 0.98)`; they do not continue the
individual deterministic trajectories.

## What the results can establish

A changed deterministic field can change attraction behavior. However, the
stochastic test counts **any visit to a threshold region**, including a
transient visit. Absence of a deterministic attractor does not make that
region unreachable under the model's additive Gaussian noise. Zero observed
crossings in a finite sample cannot establish impossibility or irreversibility.

The original source's stronger wording is preserved for provenance. Read the
[interpretation notes](docs/INTERPRETATION.md) before adopting it as a conclusion.

The included [quick-run results](examples/quick_run/README.md) document what
was actually executed. A successful process exit means execution completed;
it does not certify the original P1–P4 interpretation.

## Validation and provenance

```bash
python tools/verify_source.py
python -m unittest discover -s tests -v
```

Six focused tests passed locally. They cover the basal-term structural
distinction, short-trajectory step refinement, threshold reachability under
specified noise increments, and output-directory protection. See
[validation/README.md](validation/README.md).

GitHub Actions installs the pinned dependencies, checks the original source
hash, runs the tests, and executes quick mode. Remote GitHub jobs have not run
during this local assembly.

The original upload and source hash are recorded in
[provenance/source_manifest.json](provenance/source_manifest.json). Model
changes belong in an explicit new version; see [CONTRIBUTING.md](CONTRIBUTING.md).

License status is recorded in [LICENSE_STATUS.md](LICENSE_STATUS.md).

## License

Business Source License 1.1. Licensor: Soulshine. Non-production use is free; production use requires a commercial license from the Licensor. On 2030-12-25 the work converts to the Apache License, Version 2.0. Copies published before 2026-12-25 remain available under Apache-2.0 as published.
See [`LICENSE`](LICENSE), [`NOTICE`](NOTICE), and
[`LICENSE.md`](LICENSE.md). Soulshine holds copyright. The experiment source
`grace_state_vs_parametric.py` is unchanged (hash in `provenance/`).
