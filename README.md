# interview-prep

My interview coding problems — LeetCode and non-LeetCode — one self-contained
Python file per problem, holding the problem statement, the constraints, my
solution and a runnable test suite.

The point of the repo is twofold:

1. **A backup of my own code and test cases.** Run any file directly and it
   executes its tests, including max-constraint runs, so I can come back
   months later, change the input and play with it.
2. **A tracker.** `tools/build_tracker.py` reads the files and generates
   `docs/index.html`, which GitHub Pages serves as a table: click the problem
   name for LeetCode, click *code* for my solution.

## Layout

```
leetcode/                 one directory per topic, numbered in study order
  01-arrays-and-hashing/
  ...
  11-topological-sort/
    2050-parallel-courses-iii__topological-sort-longest-path-dp.py
  17-math-bits-matrix-and-design/
non-leetcode/             recruiter-described problems, take-homes, scratch
  recruiter-style/
  take-home/
templates/                the file template to copy by hand
tools/
  new_problem.py          scaffold a file from a LeetCode slug
  build_tracker.py        generate docs/index.html from the solution files
docs/                     GitHub Pages output (index.html is generated)
```

File names are `<leetcode-id>-<problem-slug>__<ds-algo-variant>.py`, so the
data-structure / algorithm variant is visible without opening anything, and
one problem can hold several files if I want to practise two approaches
(e.g. `__dfs-memo` alongside `__kahn-bfs`).

Topic directories match the topics in my tracker spreadsheet
(`dsa_interview_tracker`), which is the study list this repo fills in. The
spreadsheet stays the source of truth for *what to do*; this repo is the
record of *what I did*.

## Daily use

Start a problem (fetches the statement, constraints and tags from LeetCode
and writes the scaffold):

```bash
python tools/new_problem.py parallel-courses-iii --topic "Topological sort" --pattern "Kahn's algorithm + longest-path DP on a DAG"
```

Run one problem's tests:

```bash
python leetcode/11-topological-sort/2050-parallel-courses-iii__topological-sort-longest-path-dp.py
```

Run every problem's tests:

```bash
python tools/run_all.py
```

Rebuild the tracker page:

```bash
python tools/build_tracker.py
```

Then open `docs/index.html` in a browser, or let GitHub Pages serve it.

## The tracker page

Live at **https://zemingzhang1.github.io/interview-prep/**, served by GitHub
Pages from `/docs` on `main`. Rebuild it with `python tools/build_tracker.py`
and push; `docs/.nojekyll` keeps Pages from running Jekyll over it.

`python tools/build_tracker.py --standalone out.html` builds a copy for
hosting somewhere without the repo next to it: the code column becomes plain
filenames instead of links.

**This repo is public.** Personal details, employer context and the tracker
sheet's URL belong in `PRIVATE_CONTEXT.md`, which is git-ignored.

## Context and conventions

[DSA_TRACKER.md](DSA_TRACKER.md) holds the study plan, the sheet this repo
mirrors, the sync rules and the open tasks. [CLAUDE.md](CLAUDE.md) points
Claude Code at both.

See [CONVENTIONS.md](CONVENTIONS.md) for the file format — the `META` block,
the docstring sections and the test layout. `tools/build_tracker.py` reads
`META` with `ast.literal_eval`; it never imports or executes a solution file,
so a half-finished file cannot break the tracker.

Requires Python 3.11+ (uses `list[list[int]]` annotations and the stdlib only).
