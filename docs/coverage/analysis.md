# Coverage Analysis and Comparison Report

## 1. Scope and Baseline Evidence

This report completes the analysis requested by [Issue #7](https://github.com/hanyu2003/parson/issues/7).
It compares the baseline with four cumulative testing stages, evaluates the goals
in [the test strategy](../test_strategy.md), and examines representative remaining
coverage gaps. No tests or library behavior were changed for this analysis.

The original baseline was measured on 2026-11-26 at tag `baseline`, commit
`ec53fb6528b45811df9db0db22cab96a94a96a11`, with GCC 15.2.0. Its evidence was
merged in [PR #9](https://github.com/hanyu2003/parson/pull/9):

- [Original text record](baseline.txt)
- [Original LCOV summary](baseline_pic1.png)
- [Original uncovered-code screenshot](baseline_pic2.png)

These original files are preserved unchanged. The new measurements below are a
separate, consistent-toolchain comparison, not replacements for the historical record.

## 2. Versions and Measurement Method

Measurements were collected on 2026-12-26 using GCC/gcov 13.3.0 and LCOV 2.0-1.
The historical compiler was GCC 15.2.0, so the environment is not identical.
However, remeasuring the baseline reproduced all three original covered/total
counts exactly. All five stages were then measured with the same local toolchain.
Full compiler strings, commits, commands, source hashes and trace hashes are in
[metadata.json](measurements/metadata.json) and [results.json](measurements/results.json).

[PR #16](https://github.com/hanyu2003/parson/pull/16) was merged on
2026-12-26 at 02:35:46 UTC (10:35:46 UTC+08:00), producing master commit
`ad908fb95af2a06ba04f9c5109a8fb92f2f2a1c6`.
The measured Deep Copy snapshot is its head commit
`60e1199c21266cb1ed79dfd42371870678ff836c`. GitHub's merge record and the local
snapshot have the identical Git tree `6f47eef5d2d38b19ef8a64a90f8b5b3a33d40e4d`;
this is an equivalent source snapshot, not a measurement of uncommitted changes.

Each stage was exported into a fresh temporary directory and compiled with the
baseline options. The complete `tests.c` suite was executed once for coverage:

```sh
gcc -O0 -g --coverage -std=c89 -DTESTS_MAIN -o cov tests.c parson.c
./cov
lcov --capture --directory . --output-file all.info --rc lcov_branch_coverage=1
lcov --extract all.info '*/parson.c' --output-file parson.info --rc lcov_branch_coverage=1
gcov -b -c cov-parson.gcno
```

LCOV 2.0-1 accepts `lcov_branch_coverage` with a deprecation warning; it did not
prevent collection. The measurement scope is **only `parson.c`**, excluding
`tests.c`. Branch coverage means branches **taken at least once** (`BRH/BRF`),
not gcov's separate "Branches executed" metric. The final gcov output reports
98.81% branches executed but only 85.13% taken at least once; the latter is used here.

All five snapshots contain byte-identical `parson.c`, with 1,604 measured lines,
144 functions and 1,009 branches. No coverage data was accumulated across stages.
The final snapshot also passed `make all` using C89, C++ and forced hash
collisions. Those additional builds are validation only; their coverage was not
combined with the normal C89 measurement.

## 3. Stage-by-Stage Results

Every measured stage reported zero failed checks. "Passed checks" is the test
program's counter, including repeated assertions inside loops; it does not mean
independent test cases. The exit status alone is insufficient because the test
main returns zero even if a `TEST` fails; the printed failure count was checked.

| Stage | Snapshot / PR | Passed checks | Line coverage | Function coverage | Branch coverage |
|---|---|---:|---:|---:|---:|
| Baseline | `ec53fb6` / [#9](https://github.com/hanyu2003/parson/pull/9) evidence | 362 | 1347/1604 (83.98%) | 123/144 (85.42%) | 733/1009 (72.65%) |
| Array APIs | `9a20805` / [#10](https://github.com/hanyu2003/parson/pull/10) | 429 | 1416/1604 (88.28%) | 135/144 (93.75%) | 766/1009 (75.92%) |
| Object/Value APIs | `e0b0f8c` / [#12](https://github.com/hanyu2003/parson/pull/12) | 559 | 1451/1604 (90.46%) | 144/144 (100.00%) | 779/1009 (77.21%) |
| String Serialization | `b7c31c9` / [#13](https://github.com/hanyu2003/parson/pull/13) | 572 | 1478/1604 (92.14%) | 144/144 (100.00%) | 858/1009 (85.03%) |
| Deep Copy | `60e1199`, same tree as merge `ad908fb` / [#16](https://github.com/hanyu2003/parson/pull/16) | 829 | 1480/1604 (92.27%) | 144/144 (100.00%) | 859/1009 (85.13%) |

Documentation-only PRs #11 and #15 do not define additional testing stages.
The table shows cumulative snapshots after the testing PRs, not each PR's tests
in isolation. Percentages use the exact fractions, rounded to two decimals;
historical reports often displayed one decimal.

| Added stage | Newly covered lines | Newly covered functions | Newly covered branches | Branch gain (percentage points) |
|---|---:|---:|---:|---:|
| Array APIs | 69 | 12 | 33 | 3.27 |
| Object/Value APIs | 35 | 9 | 13 | 1.29 |
| String Serialization | 27 | 0 | 79 | 7.83 |
| Deep Copy | 2 | 0 | 1 | 0.10 |
| Total from baseline | 133 | 21 | 126 | 12.49 |

Line coverage increased by 8.29 percentage points and function coverage by
14.58 percentage points. The serialization stage contributed the largest branch
gain. Deep Copy's two newly covered lines are the `JSONError` case and its return
at lines 1800-1801, reached by `json_value_deep_copy(NULL)`.

![Coverage comparison across five stages](figures/coverage-comparison.png)

The figure uses identical 65-104% axes across panels to make small changes visible;
the axis does not start at zero. Dashed lines are the original goals. A
[vector SVG](figures/coverage-comparison.svg) is available for the Final Report.

## 4. Coverage Goals and Final LCOV Report

| Metric | Original goal | Final result | Outcome |
|---|---:|---:|---|
| Line | >= 92% | 92.27% | Met |
| Function | >= 98% | 100.00% | Met |
| Branch | >= 85% | 85.13% | Met |

All three goals were already met at the String Serialization stage. Deep Copy
still addresses important behavioral risks even though it changes coverage only
slightly. Goals are assessed using unrounded fractions.

![Final LCOV report for parson.c](figures/lcov-final.png)

This is a browser screenshot of the actual LCOV 2.0-1 HTML report generated from
the final trace. It displays one-decimal percentages (92.3%, 100.0%, 85.1%) and
the same counts as the table. Its "Test Date" is the HTML generation time, not
a separate test execution. The title identifies the equivalent merged version.

## 5. Representative Remaining Coverage Gaps

The final normal build leaves **124 lines and 150 branches** uncovered, with no
completely unexecuted functions. The examples below are based on the final trace
and source at `ad908fb`. They are representative, not an exhaustive classification
of every missing branch. Uncovered does not automatically mean unreachable.

| Category | Source location | Observation and reachability |
|---|---|---|
| Reachable with ordinary inputs | `json_validate`, lines 2338-2339, 2354-2357 | Empty array/object schemas and an object with fewer members than its schema can reach these uncovered returns through public APIs. These are ordinary missing input partitions, outside the four targeted testing areas. |
| Requires allocation failure | `json_value_deep_copy`, lines 1732-1746, 1753-1776, 1790-1795 | Failure to allocate a container, child copy, key or string can reach cleanup/NULL-return paths. Successful copies do not exercise them. Controlled allocator failure would be needed for systematic verification; none was added here. |
| Requires file/I/O failure conditions | `read_file`, lines 212-219; `json_serialize_to_file`, lines 1833-1842 | Missing/unopenable files, failed position queries, or write/close errors can reach these returns. Some are easy to trigger with a path; others depend on environmental or I/O failure conditions. They are not inherently unreachable. |
| Restricted by internal invariants | `json_value_deep_copy`, lines 1785-1787 | Inside the `JSONString` case, `json_value_get_string_desc` returns the address of the string field when the type is `JSONString`. With a valid live value and no concurrent mutation or memory corruption, the NULL branch cannot occur. |
| Restricted by valid type invariants | `json_value_deep_copy`, lines 1802-1803 | The switch handles all public JSON types and `JSONError`. Its default would require an unexpected internal type; public constructors do not produce such values under normal valid use. |

Source references: [validation](https://github.com/hanyu2003/parson/blob/ad908fb95af2a06ba04f9c5109a8fb92f2f2a1c6/parson.c#L2317),
[deep copy](https://github.com/hanyu2003/parson/blob/ad908fb95af2a06ba04f9c5109a8fb92f2f2a1c6/parson.c#L1717),
[file reading](https://github.com/hanyu2003/parson/blob/ad908fb95af2a06ba04f9c5109a8fb92f2f2a1c6/parson.c#L206),
[file serialization](https://github.com/hanyu2003/parson/blob/ad908fb95af2a06ba04f9c5109a8fb92f2f2a1c6/parson.c#L1826).
The retained [final trace](measurements/deep-copy/parson.info) supplies line and
branch counts. No tests were added merely to exercise these remaining paths.

## 6. Testing Value, Independent Review and Limitations

| Stage | Behavioral value beyond executing code |
|---|---|
| Array APIs | Directly verifies 12 previously uncovered APIs, valid/invalid indices, type mismatches, explicit string lengths, replacement and clearing owned descendants. |
| Object/Value APIs | Directly verifies nine previously uncovered APIs, sentinel values versus valid zero/false/empty values, nested paths, exact byte lengths and unchanged state after rejected operations. Shared implementations already had some baseline coverage. |
| String Serialization | Checks exact escaping for all control bytes, 0x1f/0x20 and DEL boundaries, pretty output, insufficient buffers and round-trip preservation. |
| Deep Copy | Checks exact content including embedded NUL, separate storage, 32 nested container levels, copied parent links, mutation independence in both directions and use after freeing the source. Its main contribution is content, ownership and lifetime verification. |

### Independent sanitizer evidence from PR #16

In an [approval review by hanyu2003](https://github.com/hanyu2003/parson/pull/16#pullrequestreview-6511899113),
submitted at 2026-12-26 02:35:38 UTC for commit
`60e1199c21266cb1ed79dfd42371870678ff836c`, the teammate reported:

> Verified locally: make all passes (829 tests) with no warnings, and ASan/UBSan report no errors.

The review's wording is preserved in [the review evidence](measurements/pr16-review.json).
Here, the count is described as **829 passed checks**, not independent test cases.
This is teammate-reported independent validation, not a sanitizer rerun performed
for Issue #7. The review does not include commands, compiler/sanitizer versions,
runtime options or complete logs, so those details and leak-detection settings
cannot be established from this source.

The reviewer also suggested allocator-failure tests as an optional, non-blocking
follow-up. Their description of all remaining Deep Copy lines as allocation-failure
cleanup is broader than this report's source analysis: lines 1787 and 1802-1803 are
defensive invariant/type paths. Section 5 separates these categories explicitly.

### Limits of the evidence

- 100% function coverage means every function was executed, not that every
  branch, input combination or contract was verified. Branch coverage is not
  full path coverage or a measure of assertion quality.
- The 829 passed checks include repetitions inside loops. Neither that count nor
  a small coverage gain is a sufficient measure of a test suite's value.
- The existing `test_failing_allocations()` reported **536 failing allocations**
  at every measured stage. Its existing flow exercises parsing and selected
  object operations; it does not call `json_value_deep_copy`.
- The new Deep Copy allocation-counter checks verify cleanup after successful
  copies and mutations. **They are not allocation-failure injection and do not
  establish correct cleanup when a copy allocation fails.** They also do not
  establish that every original test is leak-free.
- Sanitizers can detect faults exercised in their execution, but a reported clean
  run does not prove absence of memory errors on other paths or configurations.
- Compiler versions can change coverage instrumentation. The historical/local
  difference is disclosed, and baseline counts were reproduced; this does not
  guarantee identical results with arbitrary future toolchains.
- C++ and forced-collision runs are separate validation. The reported coverage is
  a normal C89 build and does not represent the union of all build configurations.

## 7. Reproduction and Evidence

See [the measurement README](measurements/README.md) for full commit mappings,
reproduction commands, source-path normalization, trace verification and figure
generation. The retained evidence includes five test/gcov summaries, five
`parson.c`-only LCOV traces, machine-readable results and metadata, the final
`make all` log and the attributed PR #16 review.

Generated binaries, `.gcda`, `.gcno`, complete `.gcov` listings and the HTML site
are not retained in version control. They can be regenerated. Only the selected
trace files are exempted from the root `*.info` ignore rule. The comparison PNG,
editable vector SVG and final LCOV screenshot are retained for the Final Report.
