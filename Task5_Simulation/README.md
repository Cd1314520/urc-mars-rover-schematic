# Task 5 simulations

Seven SPICE simulations of the rover power design. Read `REPORT.md` or `Task5_Simulation_Report.pdf` for the results.

## Run

You need KiCad (it contains ngspice), Python 3.11 or newer, `numpy` and `matplotlib`.

```
python Task5_Simulation/run_all.py            # run all seven, rewrite results, plots and REPORT.md
python Task5_Simulation/run_all.py --verify   # run in a temp folder and compare with REPORT.md
python Task5_Simulation/make_pdf.py           # REPORT.md to PDF (needs markdown-it-py and Edge or Chrome)
```

If ngspice is not found, set `NGSPICE_DLL` to the full path of `ngspice.dll`.

`--verify` returns 0 only if every simulation ran, all hand checks agree within their tolerance, and the whole new report (every table row and every number) is the same as `REPORT.md`. Another ngspice version may change the last digit of a number; then run without `--verify` first and look at what changed. A design that fails and is reported as FAIL does not count as an error.

## Files

- `params.json`: every input with value, unit, source and tag (DATASHEET, CALCULATED, ASSUMED).
- `netlists/*.cir`: the circuits. Each one also opens in ngspice by itself with its default values.
- `run_all.py`: runs the cases, the hand checks and the plots.
- `ngspice.py`: calls the ngspice library.
- `report.py`: the text of the report. The numbers come from the results.
- `results/*.csv`: all cases, `summary.csv` and `hand_checks.csv`.
- `plots/*.png`: the figures.

To try another value, change `params.json` and run `run_all.py` again.
