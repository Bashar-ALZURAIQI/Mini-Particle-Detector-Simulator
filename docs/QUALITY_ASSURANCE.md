# Phase 05 engineering audit

The audit began at `9ed2461ae2794dd53a9af61b4a06a3861e34520f` on main. The working tree was clean, origin matched the project, pip check passed and the existing suite passed all 126 tests. See the [test report](TEST_REPORT.md) for measurements and the [acceptance checklist](ACCEPTANCE_CHECKLIST.md) for scope.

## Review coverage

| Area | Files and checks |
| --- | --- |
| Simulation | src/config.py, generator.py, algorithms.py, validation.py and simulator.py. Checked validated scalar types, seed and endpoints, alignment, non-mutating kernels and exact masks. |
| Measurement | src/benchmark.py, statistics.py, environment.py, baseline.py and evidence.py. Checked timing boundaries, call order, metadata, grouping, units and preservation. |
| Reporting | src/analysis.py, visualization.py and dashboard.py. Checked preview bounds, full populations, chart labels, explicit figure cleanup and shared plotting lock. |
| Preservation | src/identity.py, exporter.py, reproducibility.py and downloads.py. Checked run ownership, batching, temporary storage, download callbacks, checksums and replay. |
| Interfaces | src/__init__.py, src/__main__.py, app.py, all six app_pages scripts and .streamlit/config.toml. Checked CLI compatibility, navigation and state separation. |
| Tests | Reviewed the existing 14 test modules and the two new audit modules. Inspected ASTs and compiled the original Python files. A basic import-name scan flagged no unused imports. Ruff, mypy and ty were unavailable. No new lint or typing packages were installed. |

The computation modules remain independent of Streamlit. Frozen result objects still contain mutable arrays, lists and dictionaries. Treat them as read-only within a session. Kernel tests check unchanged inputs. Export checks alignment, masks, counts, thresholds, schedule and summary consistency before writing. No classification kernel or benchmark timing boundary changed.

## Findings and corrections

| Severity | Reproduced issue | Correction and verification |
| --- | --- | --- |
| High | Replay accepted rehashed changes to either CSV header, summary totals, rejection percentage and environment seed. | Replay now compares exact ordered headers, configuration copies and the full regenerated summary before comparing every row. The inconsistent packages pass byte checks and fail replay in tests/test_archive_audit.py. |
| Medium | Non-object and incomplete manifests raised inconsistent TypeError or KeyError exceptions. Verification had no explicit package size budget. | Normalize structural failures to ValueError and bound package sizes. Tests cover malformed JSON, missing fields, oversized metadata, duplicate members, unexpected names and CRC failures. |
| Medium | Removing a prepared CSV left download controls available for an incomplete set. | Retain the generated file inventory and sizes. On rerun, discard stale or incomplete sets and clean up the work directory. tests/test_dashboard_audit.py also checks denied saves and missing baseline handling. |
| Low | Small chart labels and a half-width statistics table made the SD and IQR columns hard to inspect on a laptop. | Adjusted the display canvas and legend, then gave the table its own row. The laptop capture shows all eight columns. |
| Low | A disposable clone inside ignored results/ caused duplicate pytest imports. | pytest.ini sets testpaths to tests. The default command passed with both checkouts present. |

## Integrity boundaries

1. **File integrity** checks expected flat member names and multiplicity, ZIP CRCs, file lengths, SHA-256 and agreement between configuration and manifest identity. No archive is extracted.
2. **Semantic correctness** requires consistent settings, measurements, decisions and derived totals. Export validates the supplied run. Published benchmark validation checks the recorded schedule and summaries. Ordinary ZIP verification alone cannot establish scientific correctness.
3. **Seeded replay** is explicitly requested with `--replay`. It regenerates simulations only, checks both CSV headers, IDs, readings, decisions and labels, compares configuration and validates totals and percentages. It does not recreate historical timing values or inspect figure pixels.
4. **Authorship** is outside this unsigned format. Anyone replacing a file and its manifest can create consistent hashes. Use evidence from a trusted source.

Use trusted local packages. The verifier rejects files above 128 MiB, more than 11 members, aggregate declared contents above 128 MiB and individual JSON members above 64 KiB. These limits cover the supported dashboard exports tested here. Python reads the ZIP directory before the member checks. The budgets are not an isolation mechanism for untrusted inputs. The application offers no archive upload.

## Operating limits

Prepared files are session-owned. Replacing a result invalidates old downloads when the corresponding export section renders. A refresh can reset state. Streamlit may retain a disconnected session briefly, and abrupt shutdown can leave temporary files. Save locally or download before closing. A file disappearing after rendering can still interrupt an individual download. Reload the page to prepare a new set. Native tables can scroll within their containers on small screens. Browser checks are visual and functional, without formal accessibility certification.
