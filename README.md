# HydroGuard

HydroGuard is a small prototype for water leak detection, localization, and crew dispatch. The first slice reads normalized BattLeDIM telemetry exports.

Expected CSV columns: `timestamp,sensor_id,value,unit`. Export BattLeDIM data into this simple shape before loading it; raw benchmark layouts can vary by file.

Run with Python 3.10 or newer:

```sh
python -m pip install -r requirements.txt
PYTHONPATH=src python -m hydroguard.cli sample.csv
PYTHONPATH=src python -m unittest discover -s tests
```

Data files are kept outside Git.
