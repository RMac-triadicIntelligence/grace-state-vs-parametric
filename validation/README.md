# Validation record

Repository assembly: **2026-09-02**.

Environment: Linux, Python **3.12.13**, NumPy **2.3.5**, Matplotlib **3.10.8**.

| Check | Result |
| --- | --- |
| Original source bytes | Match the uploaded file; see [source_integrity.txt](source_integrity.txt). |
| Focused unit checks | Six pass; see [unit_tests.txt](unit_tests.txt). |
| Quick workflow | Completed in 8.281 seconds in this environment. |
| Quick exports | JSON, CSV, console log, and PNG generated. |
| Figure | Visually inspected; all three panels, axes, titles, and legend are visible. |
| Full scan and stochastic protocol | Not executed during assembly. |
| GitHub Actions | Configured; remote jobs have not run during assembly. |

The tests check the zero-basal origin, positive basal drift, short-trajectory
RK4 agreement at step sizes 0.02 and 0.01, two explicit noise-increment
threshold visits, and refusal to overwrite an existing output directory.
The refinement check covers three selected `k` values over a short horizon;
it is not a global error bound.

The controlled-increment tests use noise amplitude 2.0, outside the original
four test levels. Their purpose is to test a claimed absolute reachability
boundary. They are not measured rare-event frequencies or substitutes for the
full P1–P4 experiment.

The full scan alone entails 9 × 81 × 20,000 = 14,580,000 RK4 steps. A short
100-step benchmark during inspection took roughly 0.0055 seconds, suggesting
that the source header's 1–3 minute total-runtime estimate is optimistic for
this environment. This is a workload estimate, not a timed full run.

The [quick-run record](../examples/quick_run/README.md) preserves actual
observations. The runner's quick mode does not evaluate the original P1–P4
verdict. Neither zero counts nor a successful process exit establish
irreversibility.

The GitHub workflow uses the official
[checkout](https://github.com/actions/checkout) and
[setup-python](https://github.com/actions/setup-python) actions and runs only
the quick workflow after its source and unit checks.
