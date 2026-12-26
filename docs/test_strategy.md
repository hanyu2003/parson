# Test Strategy Document

## 1. Scope

| Item | Description |
|---|---|
| Target | Parson JSON library, `parson.c` (https://github.com/kgabis/parson) |
| Baseline | commit `ec53fb6` (git tag `baseline`) — line 84.0%, function 85.4%, branch 72.6% |
| Coverage tools | gcc `--coverage`, gcov, LCOV / genhtml (only `parson.c` is measured, not `tests.c`) |
| Techniques | Equivalence Partitioning (EP), Boundary Value Analysis (BVA), risk-based prioritization |
| Test oracle | Return status (`JSONSuccess` / `JSONFailure`), resulting values and types, exact serialized output, round trip `parse(serialize(x)) == x`, and no memory leaks (`g_malloc_count == 0`) |
| Out of scope | Performance, thread safety, platform-specific behavior |

## 2. Test Strategy

### 2.1 Array APIs (owner: 廖涵玉, Issue #2)

Target functions (12, all uncovered in the baseline):
`json_array_append_null / boolean / string_with_len`, `json_array_replace_null / boolean / number / string_with_len`,
`json_array_get_boolean / array / object / string_len`, `json_array_clear`

#### Equivalence Partitioning

**json_array_replace_\*** — implementation check: `array == NULL || value == NULL || value->parent != NULL || ix >= count` → `JSONFailure`

| Input | Valid partitions | Invalid partitions |
|---|---|---|
| array | non-empty array | NULL; empty array (any ix is invalid) |
| ix | 0 ≤ ix < count | ix ≥ count |
| string (string_with_len) | valid UTF-8 | NULL; invalid UTF-8 |
| len (string_with_len) | 0; normal length; length including embedded `'\0'` | — |

**json_array_append_\***

| Input | Valid partitions | Invalid partitions |
|---|---|---|
| array | empty array; non-empty array | NULL |
| string / len | same as replace | NULL string; invalid UTF-8 |

**json_array_get_\***

| Input | Partitions |
|---|---|
| array | valid; NULL |
| index | valid (0 ≤ index < count); invalid (index ≥ count) |
| element type | matches the getter; does not match (e.g. `get_boolean` on a number) |

**json_array_clear**: NULL array; empty array; array of primitive values; array containing nested arrays/objects.

#### Boundary Value Analysis

| Variable | Boundary values | Expected |
|---|---|---|
| ix / index (array with count = 3) | 0, 2 (count-1) | success |
| ix / index | 3 (count), `SIZE_MAX` | failure / NULL / -1 / 0 |
| array size | empty array (count = 0) | append: count 0 → 1; replace: failure; clear: success |
| string length | 0; length including embedded `'\0'` | stored with the exact length |

#### Risk Assessment

| Risk | APIs | Reason |
|---|---|---|
| High | replace_\*, clear | Free the old values → risk of memory leaks or use-after-free |
| High | \*_string_with_len | UTF-8 validation and embedded `'\0'` are easy to get wrong |
| Medium | append_\* | Memory reallocation when the array grows |
| Low | get_\* | Thin wrappers around `json_array_get_value` |

#### Test Cases (`test_array_apis()` in tests.c)

| ID | API | Input | Expected | Technique |
|---|---|---|---|---|
| A-01 | append_\* | NULL array | JSONFailure | EP (invalid) |
| A-02 | append_null | empty array | count 0 → 1, element is JSONNull | BVA |
| A-03 | append_boolean | true, false | get_boolean returns 1, 0 | EP (valid) |
| A-04 | append_string_with_len | len 0; first 5 chars of a longer string; `"a\0b"` with len 3 | exact length and content | EP + BVA |
| A-05 | append_string_with_len | NULL string; invalid UTF-8 `\xff\xfe` | JSONFailure, count unchanged | EP (invalid) |
| A-06 | replace_\* | ix = 0, ix = count-1 | JSONSuccess, element type changes | BVA |
| A-07 | replace_\* | ix = count, ix = `SIZE_MAX` | JSONFailure, count unchanged | BVA |
| A-08 | replace_\* | NULL array; empty array | JSONFailure | EP (invalid) |
| A-09 | replace_string_with_len | NULL string; invalid UTF-8 | JSONFailure, old element unchanged | EP (invalid) |
| A-10 | get_\* | matching element type | correct value | EP (valid) |
| A-11 | get_\* | mismatched element type | -1 / NULL / 0 | EP (invalid) |
| A-12 | get_\* | index = count; NULL array | -1 / NULL / 0 | BVA + EP |
| A-13 | clear | NULL array | JSONFailure | EP (invalid) |
| A-14 | clear | empty array | JSONSuccess, count 0 | BVA |
| A-15 | clear | array with nested array/object | count 0, nested values freed, array usable afterwards | EP (valid) |
| A-16 | all of the above | — | no memory leaks (`g_malloc_count == 0`) | Oracle |

### 2.2 Object / Value APIs (owner: 林宜頡, Issue #3)

Target functions (9, all uncovered in the baseline):
`json_object_dotset_null / boolean / string_with_len`, `json_object_dotget_object / string_len`,
`json_boolean`, `json_number`, `json_string_len`, `json_type`

Implemented: all nine target APIs, grouped into Value Accessors, DotGet,
and DotSet tests below.

#### 2.2.1 Value Accessors

##### Equivalence Partitioning

| API | Valid partitions | Invalid partitions and expected results |
|---|---|---|
| `json_boolean` | JSON boolean: false / true return 0 / 1 | number; JSON null; NULL pointer return -1 |
| `json_number` | JSON number: zero / negative / positive return the stored value | boolean; JSON null; NULL pointer return 0 |
| `json_string_len` | JSON string: empty / ASCII / embedded NUL / multibyte UTF-8 | boolean; JSON null; NULL pointer return 0 |
| `json_type` | All six JSON types return their corresponding enum | NULL pointer returns JSONError, distinct from JSONNull |

##### Boundary Value Analysis

| Variable | Representative values | Expected |
|---|---|---|
| Boolean value | false, true | 0, 1; neither is the failure sentinel -1 |
| String byte length | 0, 1 | exact length, excluding the final terminator |
| String contents | `a`, NUL, `b`; U+00E9 encoded as UTF-8 | lengths 3 and 2; no truncation at NUL or character counting |

Numbers 0, -42.5 and 42.5 are EP representatives, not numeric range boundaries.
These accessors do not perform numeric parsing or arithmetic.

##### Risk Assessment

**Low** — these APIs delegate to existing `json_value_get_*` functions
(`parson.h`: "Same as above, but shorter"). Baseline `test_suite_2` already
checks numeric/boolean values and embedded NUL through Object getters;
`test_suite_12` checks UTF-8 byte lengths through `json_value_get_string_len`.
The Array tests also exercise the shared getters. This step adds direct
short-name API verification with explicit expected values, rather than
claiming the underlying getter implementation was entirely untested.

Focus on failure sentinels versus valid zero/false/empty results, JSONNull
versus JSONError, and byte lengths. No additional allocation fault injection
is needed for these allocation-free wrappers.

##### Test Cases (`test_value_accessors()` in tests.c)

| ID | API | Input | Expected | Technique |
|---|---|---|---|---|
| V-01 | `json_type` | null, boolean, number, string, array, object; NULL pointer | matching enum; JSONError for NULL | EP |
| V-02 | `json_boolean` | false, true; number 0, JSON null, NULL | 0, 1; -1 for invalid inputs | EP |
| V-03 | `json_number` | 0, -42.5, 42.5; true, JSON null, NULL | stored number; 0 for invalid inputs | EP |
| V-04 | `json_string_len` | empty string, one ASCII byte, embedded NUL, multibyte UTF-8 | 0, 1, 3, 2 bytes | EP + BVA |
| V-05 | `json_string_len` | true, JSON null, NULL | 0 | EP (invalid) |
| V-06 | fixture lifecycle | parse fixture, inspect types, release root | fixture exists with expected count/types; allocation count returns to zero | Oracle |

#### 2.2.2 DotGet

##### Equivalence Partitioning

| Input | Valid partitions | Failure partitions |
|---|---|---|
| object | populated object | NULL object |
| path | direct key; nested key | missing final key; missing intermediate key; non-object intermediate node |
| final value for `json_object_dotget_object` | populated or empty object | string, JSON null, array return NULL |
| final value for `json_object_dotget_string_len` | empty, ASCII, embedded NUL, multibyte UTF-8 string | object, number, JSON null return 0 |

Missing paths return NULL for the object getter and 0 for the length getter.
`name` must be a non-NULL C string in these tests: the shared
`json_object_dotget_value` calls `strchr(name, '.')` without a NULL guard,
and the header does not promise NULL-name handling. This is an existing
limitation, not a newly tested failure-return contract.

##### Boundary Value Analysis

| Variable | Boundary / representative values | Expected |
|---|---|---|
| path length | empty path, with no empty key in the fixture | NULL / 0 (an empty key is not assumed universally invalid) |
| path depth | direct key and nested paths, including `outer.inner.id` via object lookup | resolve the intended node; no maximum-depth claim |
| object size | empty object | non-NULL object with count 0 |
| string byte length | 0, 1; embedded NUL and UTF-8 | exact byte count excluding the terminator |

##### Risk Assessment

**Low** for the typed wrappers; **Medium** for nested path resolution and
type mismatches along the path. Baseline `test_suite_2` already exercises
nested string/boolean/number/array lookup and missing paths through shared
`json_object_dotget_value`. Existing string-length tests cover the shared
value getter. The new tests verify the two previously uncovered public APIs,
object identity/content, and byte length through DotGet. They do not claim
that nested traversal or UTF-8 length handling was previously untested.

##### Test Cases (`test_object_dotget_apis()` in tests.c)

| ID | API | Input | Expected | Technique |
|---|---|---|---|---|
| G-01 | dotget_object | direct object; nested object with id 42 | same stored object pointer; id remains 42 | EP |
| G-02 | dotget_object | empty object | non-NULL, count 0 | BVA |
| G-03 | dotget_object | string, JSON null, array | NULL | EP (invalid) |
| G-04 | dotget_string_len | empty string, direct one-byte string, nested ASCII, embedded NUL, UTF-8 | 0, 1, 5, 3, 2; separately confirm empty string exists | EP + BVA |
| G-05 | dotget_string_len | object, number, JSON null | 0 | EP (invalid) |
| G-06 | both | missing final/intermediate key; number/null/array intermediate; absent empty key | NULL / 0 | EP + BVA |
| G-07 | both | NULL object, direct and nested paths | NULL / 0 | EP (invalid) |
| G-08 | fixture lifecycle | parse fixture, release root once after lookups | valid fixture; allocation count returns to zero | Oracle |

#### 2.2.3 DotSet

##### Equivalence Partitioning

| Input | Valid partitions | Failure partitions |
|---|---|---|
| object / name | valid object and direct or nested key | NULL object; NULL name |
| path | missing ancestors (created); existing object ancestors; existing final value (replaced) | existing non-object ancestor (number representative) |
| boolean | true, false | no invalid boolean-value partition is assumed |
| string | ASCII prefix; embedded NUL; valid UTF-8; empty result | NULL string; invalid UTF-8; byte length truncating a multibyte sequence |

Success must produce the requested value and type. Failure cases with a valid
object compare the entire root against a separately parsed expected fixture,
checking existing values and the absence of unwanted new ancestors.

##### Boundary Value Analysis

| Variable | Boundary / representative values | Expected |
|---|---|---|
| string length | 0 from a nonempty input; 1 ASCII byte; prefix length 3 of 6 | empty string; one byte; exact prefix |
| embedded NUL | three-byte buffer without a trailing terminator | all three bytes copied, including NUL |
| UTF-8 length | 1 versus 2 bytes of U+00E9 | truncated sequence fails; complete sequence succeeds |
| key length | empty key | valid key, retrievable by ordinary Object getter |
| hierarchy | direct key; two missing object ancestors; existing ancestors | create only necessary objects or replace the final value |

Tests keep every supplied length within readable buffer bounds. Oversized
lengths are not treated as a supported failure-return contract.

##### Risk Assessment

**High** — replacement and failure cleanup manage owned allocations, while
string copying must preserve explicit byte lengths. Tests replace an object
containing strings, check exact content/length and caller-buffer independence,
and verify `g_malloc_count == 0` after freeing the roots. Whole-root equality
checks detect unintended mutation after rejected operations.

Baseline `test_suite_5` already tests hierarchy creation through
`json_object_dotset_string`, invalid names, and UTF-8 validation through
ordinary Object setters. `test_suite_12` checks truncated UTF-8 construction;
`test_failing_allocations` exercises shared DotSet allocation handling through
the number wrapper. The new tests target the three uncovered wrappers and
their observable state changes. They do not exhaust allocator-failure paths;
additional fault injection remains outside this step's scope.

##### Test Cases (`test_object_dotset_apis()` in tests.c)

| ID | API | Input | Expected | Technique |
|---|---|---|---|---|
| D-01 | all three | distinct paths with two missing ancestors | JSONSuccess; correct nested values and types | EP |
| D-02 | boolean / null | true to false; boolean to null; null to boolean | updated value/type | EP |
| D-03 | string_with_len | ASCII prefix; non-terminated embedded-NUL buffer, then modify caller buffer | exact stored bytes/length; independent copy | EP + BVA |
| D-04 | string_with_len | len 0 from nonempty input; valid two-byte UTF-8 | actual empty string; exact UTF-8 bytes and length | EP + BVA |
| D-05 | string_with_len | replace object containing three strings with one-byte string | correct replacement; parent count unchanged; descendants freed | EP + BVA |
| D-06 | boolean / null / string_with_len | direct key; replace direct key; empty key respectively | correct values; final root count 5 | EP + BVA |
| D-07 | all three | numeric intermediate node | JSONFailure; entire root unchanged | EP (invalid) |
| D-08 | all three | NULL object; NULL name | JSONFailure; valid root unchanged | EP (invalid) |
| D-09 | string_with_len | NULL string at existing key; invalid UTF-8 at nested key; truncated UTF-8 at new path | JSONFailure; entire root unchanged after each call | EP + BVA |
| D-10 | fixture lifecycle | release successful and failed-operation fixtures | allocation count returns to zero | Oracle |

### 2.3 String Serialization (owner: 廖涵玉, Issue #4)

Target: `json_serialize_string` (static), tested through `json_serialize_to_string`,
`json_serialize_to_string_pretty` and `json_serialize_to_buffer`.

#### Equivalence Partitioning

| Partition | Representative values | Expected |
|---|---|---|
| Characters with short escapes | `"` `\` `/` `\b` `\f` `\n` `\r` `\t` | `\"` `\\` `\/` `\b` ... |
| Other control characters | 0x00–0x07, 0x0b, 0x0e–0x1f | `\u00XX` (lowercase hex) |
| Normal characters | printable ASCII, UTF-8 | copied unchanged |
| Invalid: buffer too small | buffer size < serialization size | JSONFailure |

#### Boundary Value Analysis

| Variable | Boundary values | Expected |
|---|---|---|
| character code | 0x1f (last escaped) / 0x20 (first unescaped) | `\u001f` / space |
| character code | 0x7f (DEL) | not escaped (JSON only requires escaping 0x00–0x1f) |
| string length | 0; 32 (all control characters) | exact output |

#### Risk Assessment

**High** — 26 escape branches (0x01–0x07, 0x0b, 0x0e–0x1f) were never executed in the baseline (found via gcov).
An incorrect escape produces invalid JSON that other parsers would reject.

#### Test Cases (`test_serialize_string_escapes()` in tests.c)

| ID | Input | Expected | Technique |
|---|---|---|---|
| S-01 | string of all 32 characters 0x00–0x1f | exact escaped output; serialization size matches; round trip equals the original | EP |
| S-02 | `"\x1f\x20"` | `"\u001f "` | BVA |
| S-03 | `"a\x7fb"` | DEL copied unchanged | BVA |
| S-04 | object `{"k\x01": "v\x1e"}`, pretty serialization | key and value both escaped | EP |
| S-05 | serialize `"\x01\x02"` into a 4-byte buffer | JSONFailure | EP (invalid) |
| S-06 | all of the above | no memory leaks | Oracle |

### 2.4 Deep Copy (owner: 林宜頡, Issue #5)

Target: `json_value_deep_copy`

#### Equivalence Partitioning

| Partition | Representative inputs | Expected behavior |
|---|---|---|
| Scalar values | null, false/true, zero and signed fractions | A distinct value with the same type and content |
| Strings | empty, one byte, embedded NUL, multibyte UTF-8 | Independently allocated storage; exact length and bytes preserved |
| Containers | empty array/object, mixed object with array descendants | Same members and array order; descendants are copied independently |
| Deep nesting | 16 alternating object/array pairs above an object leaf | All 32 container levels preserved; copied children refer to copied parents |
| Attached subtree | object already owned by an array | Copy starts with no parent and can be attached to another container |
| Invalid input | NULL pointer (distinct from JSON null) | Returns NULL |

#### Boundary Value Analysis

- String lengths 0 and 1, plus `a\0b` (3 bytes) to catch accidental `strlen` truncation.
- Empty containers (0 elements/members) remain valid and accept their first insertion.
- Root copies have no parent; nested values belong to their new parent.
- A 32-level mixed structure exercises repeated recursion. This is a representative
  depth test, not a claim about maximum supported depth or stack limits.

#### Risk Assessment

| Risk | Test oracle |
|---|---|
| Scalar type/value changed during copying | Explicit type, boolean and numeric checks |
| String truncated at NUL or bytes altered | Exact length and `memcmp`, including the trailing terminator; UTF-8 byte check |
| Descendants or string buffers shared | Distinct pointers; modify copy and source separately and compare against independently parsed expectations |
| Object keys, members or array order lost | Whole-tree comparison, including an empty key and mixed array elements |
| Parent pointers copied from source | Check every level of the nested copy and reattach a copied subtree |
| Copy lifetime tied to source | Free source, then read/use the copy and copied subtree |
| Allocations leaked during successful copies | Allocation counter returns to zero after each scalar/container case and each structural scenario |

Existing `test_suite_4()` checks equality after copying a file fixture, and
`test_suite_6()` checks inequality after changing an original array. The new tests
extend these with explicit content oracles, deep descendant changes, both mutation
directions and independent ownership. Allocation-failure injection is outside this
issue's scope; the new allocation checks do not claim to cover failure cleanup.

#### Test Cases

| ID | Function / scenario | Expected result | Design |
|---|---|---|---|
| C-01 | `test_deep_copy_types()`: null, booleans, numbers | Distinct root, same type and exact value | EP |
| C-02 | Empty/one-byte/NUL-containing/UTF-8 strings | Separate buffers, exact bytes and length after freeing source | EP, BVA |
| C-03 | Empty array/object | Zero count, then successful first insertion | BVA |
| C-04 | NULL input | NULL result, no outstanding allocation | EP (invalid) |
| C-05 | `test_deep_copy_nested()`: 32 container levels | Shape, count, parent links and leaf value preserved; leaf mutation affects only copy | Risk |
| C-06 | `test_deep_copy_independence()`: modify copied nested object/array and root members | Original equals independently parsed initial fixture; copy equals expected modified fixture | EP, Risk |
| C-07 | Modify and clear original descendants, then free original | Copy still equals expected modified fixture | Risk |
| C-08 | Copy attached object subtree, free source, attach copy elsewhere | Detached root, preserved content, correct new parent | BVA, Risk |
| C-09 | All new scenarios | Allocation count returns to zero after cleanup | Oracle |

## 3. Coverage Goals

| Metric | Baseline | Goal |
|---|---|---|
| Function | 85.4% | ≥ 98% |
| Line | 84.0% | ≥ 92% |
| Branch | 72.6% | ≥ 85% |

Coverage is only a supporting metric: every test must also check behavior with assertions
(return values, resulting state, exact output), not just execute code.
