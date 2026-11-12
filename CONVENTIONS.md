# File conventions

One problem, one file, self-contained. No imports from this repo — a solution
file must be runnable on its own and pasteable into the LeetCode editor with
only the `class Solution` part.

## Name

```
<leetcode-id>-<problem-slug>__<ds-algo-variant>.py
2050-parallel-courses-iii__topological-sort-longest-path-dp.py
```

Non-LeetCode problems have no id:

```
<problem-slug>__<ds-algo-variant>.py
total-market-cap-by-index__hash-map-aggregation.py
```

Two approaches to the same problem are two files differing in the variant
suffix. The variant is the thing worth remembering — the file name should say
*why* this problem is in this directory.

## Location

`leetcode/<nn>-<topic>/` where the topic matches the tracker spreadsheet.
Non-LeetCode work goes in `non-leetcode/recruiter-style/`,
`non-leetcode/take-home/`, or `non-leetcode/_scratch/` (files and directories
starting with `_` are skipped by the tracker).

## Structure

Five parts, in this order.

### 1. Module docstring

```
<id>. <Title>                                                   [Difficulty]
===============================================================================
LeetCode : <url>
Topic    : <tracker topic>
Pattern  : <ds / algorithm variant>
Tags     : <LeetCode's own tags>

PROBLEM (verbatim)
-------------------------------------------------------------------------------
The statement, word for word. Not a paraphrase — re-reading the exact wording
is half of why the file exists.

EXAMPLES
-------------------------------------------------------------------------------
Every example, with its explanation.

CONSTRAINTS / TEST SCALE
-------------------------------------------------------------------------------
The constraints list verbatim, then "What the scale implies" in my own words:
  * which complexity passes and which TLEs
  * overflow, recursion-depth and memory traps the numbers imply
  * degenerate inputs the constraints still allow (empty arrays, n = 1)

APPROACH
-------------------------------------------------------------------------------
The invariant or recurrence in two or three lines — what I would say out loud
before writing code — then Time and Space.
```

### 2. `META`

A plain dict of literals (no function calls, no f-strings) so the tracker can
read it without executing the file:

```python
META = {
    "source": "leetcode",       # "leetcode" | "non-leetcode"
    "id": 2050,                 # None for non-LeetCode
    "title": "Parallel Courses III",
    "slug": "parallel-courses-iii",
    "url": "https://leetcode.com/problems/parallel-courses-iii/",
    "difficulty": "Hard",       # Easy | Medium | Hard
    "topic": "Topological sort",
    "pattern": "Kahn's algorithm + longest-path DP on a DAG",
    "status": "Done",           # Not started | In progress | Done | Redo
    "date_done": "2026-11-10",  # YYYY-MM-DD
    "time_complexity": "O(n + m)",
    "space_complexity": "O(n + m)",
    "notes": "What tripped me up, in my own words.",
}
```

`status` uses the same four values as the spreadsheet, and the spreadsheet is
the source of truth for it. **Redo** means solved with a hint or wrong — retry
in a few days; such a file also carries an optional `redo_after` date, and
keeps its original `date_done` so the first solve is still on the record.

Optional keys any file may add, ignored by the tracker unless it knows them:
`runtime`, `memory`, `submission_id`, `attempts`, `redo_after`, `variant_of`.

### 3. `class Solution`

LeetCode's exact signature, so the body pastes straight back into the editor.
Comments explain the *why*, not the syntax.

### 4. `CASES`

A list of `(name, kwargs, expected)`. `kwargs` matches the solution method's
parameters, which keeps the call site readable and the inputs easy to edit:

```python
CASES = [
    ("example 1", {"n": 3, "relations": [[1, 3], [2, 3]], "time": [3, 2, 5]}, 8),
    # --- edge cases -------------------------------------------------------
    ("single course, no relations", {"n": 1, "relations": [], "time": [7]}, 7),
]
```

Always include every LeetCode example, then the edge cases the constraints
allow: smallest legal input, empty collection, no edges, a pure chain, all
elements equal, maximum values.

Where the constraints permit a degenerate shape at full size, add a
`_stress_*()` builder that generates it and have `main()` time the run. For
2050 that is a 50 000-long chain (which is what breaks a recursive solution)
and a 50 000-edge fan-in.

### 5. `main()`

Prints the header, runs every case, prints `PASS`/`FAIL` with the input,
expected and actual for failures, prints the stress timings, and returns a
non-zero exit code if anything failed:

```python
if __name__ == "__main__":
    raise SystemExit(main())
```

That exit code is what `tools/run_all.py` reports on.

## After finishing a problem

```bash
python leetcode/<topic>/<file>.py     # all green
python tools/build_tracker.py         # refresh docs/index.html
```

Then set `status` and `date_done` in `META` — and, if I am keeping the two in
step, the same row in the spreadsheet.
