# Supervisor questions and answers

Use these prompts to rehearse with the [source walkthrough](DEVELOPER_STUDY_GUIDE.md). Demonstrate one boundary case and one calculation yourself. Describe your own contributions and AI assistance accurately. Identify anything you still need to investigate.

## Model and correctness

**1. Why build this project?** A small selection rule makes correctness easy to check while exposing how implementation choices affect execution time. The same inputs support analysis, timing and replay.

**2. What does “detector” mean here?** Each row represents an abstract reading. Synthetic intensity and noise have no physical units. There is no geometry, particle transport, calibration or detector response model.

**3. Why use independent uniform integers?** They give a transparent reference probability and repeatable test inputs. Real distributions could be correlated or skewed, which would change acceptance and potentially loop timing.

**4. Which boundary matters most?** Both matter. (70, 19) passes, (69, 19) fails and (70, 20) fails. With a noise cutoff of zero no valid noise value passes.

**5. Why is the prediction above six percent?** There are 31 permissible intensities, including both endpoints, and 20 permissible noise values. Independence gives 31 × 20 / 101² = 620/10201 ≈ 6.0778355%.

**6. Does 6.21% indicate a bug?** The expected count in 10,000 is about 608 with a model SD around 24. Observing 621 is plausible. Check individual labels using the rule to assess correctness.

**7. Is seed 42 enough?** Preserve the NumPy version, generator, draw order, count and dtype. The generator draws intensities before noise. Changing the count moves the start of the noise stream. Preserve thresholds to reproduce decisions.

**8. Could both classifiers be wrong?** Yes. A shared wrong boundary could produce identical masks. Explicit tests with known answers complement cross-checking.

**9. Why compare masks instead of totals?** [True, False] and [False, True] each accept one signal. Shape, Boolean dtype and ordered element equality protect the identity of every accepted row.

## Cost and experimental design

**10. How much memory does a million-row simulation need?** For the five primary arrays, int32 IDs use four bytes per row, two uint8 fields use two and two Boolean masks use two more. That totals 8,000,000 payload bytes. Temporaries, objects, plots, tables and downloads add memory. Peak RAM was not measured.

**11. Why can a loop that skips comparisons lose?** It still performs Python indexing and control flow per row. NumPy executes comparisons in compiled loops across whole arrays, including the noise values skipped by Python.

**12. Is vectorization constant time?** Both algorithms are O(n). The output is O(n) for each. The loop uses constant extra workspace and NumPy uses a temporary O(n) noise mask. A smaller time coefficient can make a large practical difference.

**13. Is this a fair comparison?** Both kernels use the same validated arrays, rule and Boolean output contract. The comparison concerns a Python loop indexing NumPy arrays versus NumPy operations. It cannot rank every possible Python implementation.

**14. What exactly was timed?** One classifier call including mask allocation, using differences between perf_counter_ns readings. Validation, generation, equivalence checks, plotting and file access fall outside.

**15. Why warm up and alternate?** Three warm-ups per method exercise first-use paths. Alternating order distributes first-position effects. With 15 pairs Python starts eight times. Neither step eliminates system noise.

**16. Why 120 observations?** Four sizes × two methods × 15 timed calls. Initial checks and warm-ups are separate. No timed observation was discarded. These are repeated calls on reused inputs, so they do not represent 120 independent machines or datasets.

**17. Why use the median?** A long scheduling delay can pull the mean upward. The middle observation resists that influence. At 10,000 signals the NumPy mean was about 0.02317 ms compared with a 0.0163 ms median.

**18. How do SD and IQR differ?** Population SD uses every squared deviation from the mean and divides by the observation count before taking the square root. IQR spans the middle half from Q1 to Q3. Points beyond the whiskers still contribute to the summary.

**19. Is 239.87× a percentage?** It is the ratio 119.0248 / 0.4962. The corresponding median time reduction is about 99.58%. Throughput divides one million by 0.0004962 seconds, about 2.02 billion signals per second for classification alone.

**20. Why did speedup fall after 100,000?** The measured medians scaled differently. Cache behavior and scheduling are possible influences, but this experiment did not isolate them. Repeating under controlled load and collecting hardware counters would help test explanations.

**21. Does a nanosecond timer guarantee precision?** The unit is nanoseconds. Clock resolution, call overhead and scheduling limit interpretation, particularly for the 0.0022 ms median. A separate batched study could quantify sensitivity to timer overhead.

## Dashboard, evidence and quality

**22. Can changing an input relabel an old result?** Completed settings travel with the result in session state. Pending edits display a warning. Only a successful new simulation replaces the stored result. Published and live benchmarks remain separate.

**23. Why do I see fewer points than signals?** The scatter uses up to 3,000 deterministic indices without replacement. Equal coordinates overlap. Full counts and histograms include every row. Preview shows up to 100 matching rows.

**24. What does the manifest prove?** It records sizes and SHA-256 digests for expected payloads. Matching a trusted manifest supports byte integrity. An unsigned manifest can be replaced along with the files, so matching hashes cannot prove authorship.

**25. Can a package pass integrity checks and fail replay?** Yes. A modified header and recomputed digest can match. Replay checks expected headers, regenerated values, decisions and the complete summary. It does not compare figure pixels.

**26. Can we replay the timings?** We can recompute historical statistics from the 120 records. Running the schedule again generates new measurements. The historical completion timestamp remains unknown.

**27. What defect did testing reveal?** Earlier replay accepted some rehashed header, summary and environment edits. The corrected checks reject them. Another regression left incomplete downloads visible after a CSV disappeared. Reruns now invalidate incomplete prepared sets. See the [audit](QUALITY_ASSURANCE.md).

**28. What remains imperfect?** A file can disappear after controls render. Refreshing can lose session state. Save important results early. Browser checks covered selected layouts without establishing formal accessibility compliance.

**29. What do the 144 tests and CI establish?** The suite checks generation, validation, boundaries, equivalence, scheduling, statistics, charts, state and export failures. Windows and Ubuntu jobs install pinned dependencies and run the suite. Passing tests cannot guarantee correctness for every input or equal timing across systems.

**30. What would you study next?** Vary selectivity while holding size fixed to examine short-circuit behavior. Repeat on several machines, measure memory separately and document uncertainty before generalizing speedups.
