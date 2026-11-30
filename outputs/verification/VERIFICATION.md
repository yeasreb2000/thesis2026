# Experiment verification

Overall status: **PASS**

Independent checks passed: **18/18**

| Check | Status | Evidence |
|---|---:|---|
| data audit | PASS | The pairing and mask audit reports PASS. |
| input hash: ai4i2020.csv | PASS | dc6630cd9b1f0f853922fad78a1b6436570d3f1ec863f1dd5c4340ac56bc8a8e |
| input hash: AI4I-PMDI.csv | PASS | bace1346860a1ee879f8b8111a4f48c5ee573e537a8165c2c3db6aa3812a329c |
| completed run | PASS | orders=['date', 'udi'], fold_limit=None |
| source hash: run_experiments.py | PASS | e9855fd38e21dd2932d6cb21b51af0d48f209a201e033dbd8b8fd7b043b9e30d |
| source hash: common.py | PASS | 54d809cfabf3448a7266e4b9f7d649f1f78a645c7664028af9abd94b8a6ff59a |
| grouped partitions | PASS | Every System has one role per fold and appears in outer test exactly once. |
| validation false-alarm budgets | PASS | Checked 4,080 fold/policy/model/budget thresholds with tied scores. |
| prediction controls | PASS | Checked 1,422,720 saved predictions. |
| out-of-fold completeness | PASS | All 144 saved combinations contain 9,880 out-of-fold rows. |
| unique row identity | PASS | No UDI is duplicated inside a saved out-of-fold policy/model combination. |
| policy invariants | PASS | Fixed controls are constant and the labelled oracle covers every designated failure. |
| prediction-to-metric reconciliation | PASS | Recomputed 2,880 saved fold evaluations; discrepancies=0. |
| System-to-fold reconciliation | PASS | Reconciled 990 primary fold/policy/seed groups. |
| primary denominator | PASS | Date order has 9,880 scored rows, 342 all failures and 323 designated failures. |
| timestamp-tie flag | PASS | Flagged 3 outcomes whose preceding inspection has the same timestamp. |
| stochastic replications | PASS | Random, frequency-matched and global-matched policies each use seeds 0–29. |
| exact full reproduction | PASS | A fresh run exactly reproduced every artifact, including 1,422,720 prediction rows. |

The verifier recomputes alarms, confusion counts, package coverage and Average Precision from the saved row-level predictions. It also reconciles System-level counts with fold-level outputs. A PASS is an internal reproducibility check, not evidence that this synthetic benchmark represents a deployed factory.
