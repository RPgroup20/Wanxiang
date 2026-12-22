# Question 1 reproduction: Anna (2456021)

Team: **RPgroup20**. Team fork: <https://github.com/RPgroup20/Wanxiang>.
Contributor: <https://github.com/tanaerdene13-png>.

The unchanged Route-B example was executed on 2026-12-21 at upstream commit
`065315cc5542dcdc6963332a47c5f21e691dbae8`.

| Model | Validation rank | Validation MAE | Validation RMSE | Test MAE | Test RMSE |
|---|---:|---:|---:|---:|---:|
| AutoRidge | 1 | 0.499290 | 0.961381 | 0.350358 | 0.697265 |
| SeasonalNaive | 2 | 0.508167 | 1.031854 | 0.372719 | 0.775818 |

AutoRidge was selected using validation MAE. Test MAE is about 6.00% lower than SeasonalNaive.
Each evaluation interval has 32 complete 96-step windows (3,072 points).
Units remain on the original CSV scale; no unverified capacity or time-zone assumptions are made.
Both adapters use past target values only, despite the weather columns in the data contract.

## Materials

See [report.pdf](report.pdf), [report.txt](report.txt), [speech.txt](speech.txt),
[power_comparison.png](power_comparison.png), the CSV/JSON evidence, and
[the self-contained bundle](q1_anna_2456021_bundle.zip).
The PDF is the original standalone section from December 21; the confirmed team details are recorded above for the final combined report.

## Reproduction from this repository

Use a separate CPython 3.12 environment (actual version: 3.12.12).
From the repository root:

```bash
python -m pip install -r packages/energy-expert/coursework/q1_anna_2456021/requirements.txt
python packages/energy-expert/coursework/q1_anna_2456021/run_q1.py
```

New outputs go to `rerun_results/`, leaving committed evidence intact.
The launcher uses the original `examples/pvod_models_pipeline.py` with:

```text
--models SeasonalNaive AutoRidge --h 96 --step 96 --context 672
--season-length 96 --num-samples 3 --top-k 2
--plot --plot-windows 1 --plot-seed 42
```

Standard-library-only evidence/source check:

```bash
python packages/energy-expert/coursework/q1_anna_2456021/run_q1.py --verify-saved
```

Alternatively, extract the self-contained bundle and follow its README.
Dependencies are the minimal CPU closure matched to the upstream lockfile, not the entire optional backend environment.
Python/NumPy and plot seeds: 42. Upstream Optuna seed: 0. Numerical thread count: 1.

## Protocol and contribution

The original loader deduplicates and keeps the 15,802-point continuous tail, without interpolation.
Splits are chronological 60%/20%/20%. Hyperparameters are selected from three candidates using 91 inner rolling windows within training.
Validation ranks models, and test data are held out for final evaluation.
Weights are fitted once before each validation/test interval and stay frozen within it.

Anna's contribution covers the data audit, execution setup, reproduction, metric verification, figures and the Question-1 report.
Models and the main workflow are credited to the upstream project. No upstream core code is changed.
Questions 2 and 3 are outside this contribution. Public logs replace local absolute paths with `[LOCAL]` without changing numerical evidence.
