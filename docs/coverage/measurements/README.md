# Coverage Measurement Evidence

Measured on 2026-12-26 for Issue #7. See [analysis.md](../analysis.md) for interpretation.
All normal-build runs reported zero failed checks. No new tests were introduced.

## Contents

- `metadata.json`: tool versions, measurement timestamp, commands and source-tree equivalence.
- `results.json`: complete snapshot commits, PR numbers, passed checks, covered/total counts and SHA-256 hashes.
- Each stage directory: `summary.txt` (test output, gcov summary, LCOV totals) and `parson.info` (only `parson.c`).
- `deep-copy/make-all.txt`: final C89, C++ and forced-collision validation output; excluded from coverage aggregation.
- `pr16-review.json`: selected public GitHub review fields, including the exact body, author, URL, time and reviewed commit. Sanitizer results are teammate-reported, not rerun here.
- `.gitignore`: exact exceptions for these five traces. All other generated coverage artifacts remain ignored by the repository's rules.

The original files `../baseline.txt` and `../baseline_pic*.png` are historical evidence
and have not been overwritten. The `baseline/` directory here is the new GCC 13.3.0 rerun.

## Source snapshots

| Stage | Measured snapshot |
|---|---|
| baseline | `ec53fb6528b45811df9db0db22cab96a94a96a11` |
| array | `9a20805585f6aad2ff074deaeab41ec0c526b09f` |
| object-value | `e0b0f8c22539c3a9bb736969410744a497d445f4` |
| serialization | `b7c31c9b10dbda6ab6dbd5a229c8ccf0e474320c` |
| deep-copy | `60e1199c21266cb1ed79dfd42371870678ff836c` |

The final snapshot has the same complete tree as merge commit
`ad908fb95af2a06ba04f9c5109a8fb92f2f2a1c6`:
`6f47eef5d2d38b19ef8a64a90f8b5b3a33d40e4d`. This equivalence was checked
against GitHub's merge commit record. Full source hashes are in `results.json`.

## Reproduce a measurement

From a repository containing the desired commit, export a fresh snapshot. Repeat
with each full commit above; do not reuse counters from a previous run.

```sh
snapshot=60e1199c21266cb1ed79dfd42371870678ff836c
measurement_dir=$(mktemp -d)
git archive "$snapshot" | tar -x -C "$measurement_dir"
cd "$measurement_dir"
gcc -O0 -g --coverage -std=c89 -DTESTS_MAIN -o cov tests.c parson.c
./cov
lcov --capture --directory . --output-file all.info --rc lcov_branch_coverage=1
lcov --extract all.info '*/parson.c' --output-file parson.info --rc lcov_branch_coverage=1
gcov -b -c cov-parson.gcno
```

Use GCC/gcov 13.3.0 and LCOV 2.0-1 for the comparison recorded here. Confirm printed
`Tests failed: 0` and the expected passed-check count, rather than relying only on
the process exit code. `make all` may be run separately for additional validation;
do not merge its instrumented variants into this baseline-compatible measurement.

## Trace portability and verification

For version control, the sole `SF:` line in each extracted trace was normalized
from an absolute temporary path to `SF:parson.c`. No hit counts, branch records,
function records or totals were changed. `results.json` stores both the original
and normalized trace hashes; only the normalized traces are committed candidates.
All five source snapshots have the same `parson.c` SHA-256.

To render a retained trace, set `report_repo` to the checkout containing this report
and run from a fresh source export as above:

```sh
report_repo=/absolute/path/to/parson
cp "$report_repo/docs/coverage/measurements/deep-copy/parson.info" retained.info
genhtml retained.info --branch-coverage --output-directory html \
    --title 'Parson - Deep Copy merged (ad908fb)'
```

Because the current directory contains the matching `parson.c`, genhtml can resolve
the relative source path. `html/index.html` provides the summary and links to annotated
source. LCOV's displayed "Test Date" is report generation time. The retained screenshot
was captured from the original final-stage trace before its source path was normalized;
normalization does not affect its counts. Full HTML output is intentionally not stored.

## Figures for the Final Report

- [Comparison PNG](../figures/coverage-comparison.png): high-resolution raster image.
- [Comparison SVG](../figures/coverage-comparison.svg): editable vector image.
- [Final LCOV screenshot](../figures/lcov-final.png): actual browser capture, not a reconstructed chart.

Regenerate the comparison with Python and Matplotlib (generated here with 3.11.2):

```sh
python3 docs/coverage/plot_comparison.py
```

The script reads `results.json`; it does not rerun tests. The LCOV screenshot was
captured with headless Chrome at 1500 x 360 from the generated directory summary
showing the single `parson.c` entry. The browser version is not part of the coverage
measurement toolchain.
