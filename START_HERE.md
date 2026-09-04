# Start here

Repository: [grace-state-vs-parametric](https://github.com/RMac-triadicIntelligence/grace-state-vs-parametric)

```bash
python -m pip install -r requirements.txt
python tools/verify_source.py
python -m unittest discover -s tests -v
python run.py quick
```

Quick mode writes a PNG, JSON, CSV, and console log under a new `runs/` directory.
Full mode (`python run.py full`) is much heavier and uses the original experiment settings.

Interpretation limits: [docs/INTERPRETATION.md](docs/INTERPRETATION.md).
