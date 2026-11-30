# Reproducing the experiment

Run the commands from the repository root with Python 3.12.

```bash
python -m venv --system-site-packages .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python src/audit_data.py
.venv/bin/python src/run_experiments.py --output outputs/runs/final --orders date udi
.venv/bin/python src/verify_results.py
.venv/bin/python src/analyze_results.py
MPLCONFIGDIR=/tmp/thesis-matplotlib .venv/bin/python src/make_figures.py
```

`run_experiments.py` refuses to overwrite an existing output directory. Use a new directory for a fresh reproduction, then pass it to the verifier with `--source`.

The authoritative input hashes are recorded in `data/raw/README.md`. The final run manifest records Python and package versions plus hashes of the runner and shared model code.
