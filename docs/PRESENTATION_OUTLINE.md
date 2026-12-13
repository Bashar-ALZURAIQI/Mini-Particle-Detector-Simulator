# Mini Particle Detector Simulator

Bashar Alzuriqi · Supervisor Aasim · Engineering Career Launch Program (ECLP)

1. **Project title and identity.** Introduce the comparison between sequential Python and NumPy vectorization.
2. **Problem and objectives.** Show the [selection plot](evidence/simulation/intensity_vs_noise.png). Can we reduce time while preserving decisions? Contrast (70, 19) with (70, 20).
3. **Architecture.** Trace CLI and dashboard inputs through generation, classification, verification, analysis and export.
4. **Two implementations.** Explain scalar short-circuit evaluation versus whole-array comparisons. Both take O(n) time. NumPy uses a temporary noise mask.
5. **Experiment.** Reuse validated inputs. Alternate order for 15 pairs after three warm-ups per method at each size. Keep all 120 measurements. Identify the [machine](evidence/environment.json).
6. **Results.** Present the [median table](evidence/benchmark_summary.csv) in milliseconds. Speedups in ascending size order are 56.36×, 128.75×, 286.40× and 239.87×. Discuss the decline after 100,000.
7. **Dashboard and replay.** Use the [actual export screen](screenshots/experiment-export.png) to distinguish integrity checks from regenerating the simulation.
8. **Validation and scope.** Compare 621/10,000 with 60,762/1,000,000. Mention exact agreement, 144 tests and Windows and Ubuntu CI. Limit conclusions to synthetic signals and the measured implementations.
