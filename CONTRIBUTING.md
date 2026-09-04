# Contributing

Start with [the interpretation notes](docs/INTERPRETATION.md) and the exact
settings in [the included quick run](examples/quick_run/results.json).

```bash
python -m pip install -r requirements.txt
python tools/verify_source.py
python -m unittest discover -s tests -v
python run.py quick
```

The normalized source is a preserved snapshot. Introduce an explicit new
version for equation, threshold, noise-model, or protocol changes. Keep the
original file and its hash available for comparison. Do not update the hash
merely to hide that a historical source changed.

Report the mode, seed, integration step, noise amplitudes, horizon, number of
runs, and initial-state rules with results. Separate finite observations from
claims about all noise levels, all times, or unreachable states. A protocol
change should identify the specific claim it can test.

Use a new output directory for each run. Keep exploratory results distinct
from the checked-in `examples/quick_run` record.

Repository reuse terms remain undecided; see
[LICENSE_STATUS.md](LICENSE_STATUS.md).
