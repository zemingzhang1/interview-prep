# CLAUDE.md

Interview prep repo: one self-contained Python file per problem, holding the
problem statement, the constraints, Apollo's own solution and a runnable test
suite.

Read these first:

- **[DSA_TRACKER.md](DSA_TRACKER.md)** — the goal, the Google Sheet this repo
  mirrors, the sync rules, the study plan and the open tasks. Start here.
- **[CONVENTIONS.md](CONVENTIONS.md)** — the file format: naming, the `META`
  dict, the docstring sections, how test cases are written.

Working rules:

- The solution in a file is **Apollo's own submission**, kept verbatim. Do not
  rewrite it, tidy it or "improve" it. If a better approach is worth recording,
  add a separate variant file (`__<variant>.py`) and cross-link the two —
  see the two files for 2050 in `leetcode/11-topological-sort/`.
- Pull his code from LeetCode rather than reconstructing it; he is signed in
  through the Claude in Chrome extension, and a submission URL is enough.
- Always run `python tools/run_all.py` and `python tools/build_tracker.py`
  after adding or changing a solution.
- Do not edit the `Progress` tab of the sheet, and do not delete sheet rows or
  repo files without asking.
- Python 3.11, standard library only.
