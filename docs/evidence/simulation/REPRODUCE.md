# Reproduce the live simulation

Run ID `011f0ad1-9a19-41d6-886d-1cf301271a5a`. Source revision `30d71a99f26bc75e4f37fb8f68d50fac02b7b90b`.
Use Python 3.12.5 and NumPy 2.5.5 with this project's pinned requirements.
In PowerShell from the project root, install dependencies only if missing in the virtual environment.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src --count 10000 --seed 42 --min-intensity 70 --max-noise 20
```

Intensity includes its lower bound. Noise excludes its upper bound. Expect 621 accepted and 9,379 rejected. Both Boolean masks must agree in ID order. The scatter uses 3,000 of 10,000 readings selected deterministically without replacement. CSVs contain every reading.

Use the Phase 04 or later verification utility from the project root.
Replace the example ZIP path with your own. Add --replay for a simulation to compare every
ID, intensity, noise value and both decisions. Verification checks all member sizes and SHA-256
digests against manifest.json. The manifest excludes itself. It does not authenticate the author.

```powershell
.\.venv\Scripts\python.exe -m src.reproducibility experiment.zip
```
