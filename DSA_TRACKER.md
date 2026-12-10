# DSA interview tracker: context for Claude Code

Keep this file at the repo root. Update the **Progress log** and **Open tasks**
sections whenever work is done.

> **Reconciled 2026-11-12.** This file was drafted in a claude.ai chat before
> the repo existed, so it described a layout that was never built. The repo
> structure, sync rules and access notes below have been corrected to match
> what is actually here. The goal, sheet structure, study plan and context are
> unchanged. See [Divergences from the original draft](#divergences-from-the-original-draft)
> for exactly what changed and why — two points need a decision.

## Goal
Apollo is preparing for big-company coding interviews (medium and hard). A
curated list of 177 LeetCode problems, grouped by topic, is tracked in a Google
Sheet. This repo holds his solutions. The sheet and the repo must stay in sync.

- **Sheet (source of truth for status):** a private Google Sheet (URL and ID in `PRIVATE_CONTEXT.md`, which is not in this repo)
- **Repo:** https://github.com/zemingzhang1/interview-prep (public; copied
  2026-12-09 from ZMZ-commits/interview-prep with full history; the old repo was
  deleted 2026-12-10) — local
  working copy at `F:\Projects\interview-prep`
- **Tracker page:** https://zemingzhang1.github.io/interview-prep/ (GitHub
  Pages, served from `/docs` on `main`)
- **Language:** Python 3.11.

## Sheet structure
Tabs: `Tracker`, `Progress` (formulas, do not overwrite), `Popular lists`
(reference only).

`Tracker` columns (header in row 1, data from row 2, 177 data rows):

| Col | Header | Notes |
|---|---|---|
| A | # | Stable ID, never renumber |
| B | Topic | One of the 17 topics below |
| C | Problem (click to open) | Hyperlink to `https://leetcode.com/problems/<slug>/` |
| D | Difficulty | Easy / Medium / Hard |
| E | Data structure / algorithm | What the problem teaches |
| F | Status | Dropdown: Not started, In progress, Done, Redo |
| G | Date done | yyyy-mm-dd |
| H | Notes | Free text |
| I | Repo link | URL of the solution file on GitHub, filled when a problem is solved |

Do not shift existing columns — the `Progress` formulas reference B, D and F.

Note that `#` is not row order: #175–177 were inserted inside the Topological
sort block (rows 113–115), so the sheet runs 1…111, 175, 176, 177, 112…174.
**Find rows by slug, never by arithmetic on the row number.**

Topics (17): Arrays and hashing, Two pointers and sliding window, Stack,
Binary search, Linked list, Trees and BST, Tries, Heaps, Backtracking, Graphs,
Topological sort, Advanced graphs, Dynamic programming 1D, Dynamic programming
2D, Greedy, Intervals, Math bits matrix and design.

## Repo layout
```
leetcode/<nn>-<topic-slug>/<leetcode-id>-<leetcode-slug>__<variant>.py
non-leetcode/recruiter-style/<slug>__<variant>.py
non-leetcode/take-home/
templates/solution_template.py
tools/new_problem.py        scaffold a file from a LeetCode slug
tools/run_all.py            run every file's tests
tools/build_tracker.py      generate docs/index.html from each file's META
docs/index.html             the GitHub Pages tracker page (generated)
tracker/tracker.csv         snapshot export of the Tracker tab  <-- not built yet
DSA_TRACKER.md              this file
CONVENTIONS.md              the full file format
```

- `<nn>` is the topic's position in the study list, so directories sort in
  study order: `leetcode/11-topological-sort/`.
- `<variant>` is the data structure / algorithm actually used, in kebab-case.
  It is what makes two approaches to one problem two files:

  ```
  leetcode/11-topological-sort/2050-parallel-courses-iii__topological-sort-longest-path-dp.py
  leetcode/11-topological-sort/2050-parallel-courses-iii__kahn-flat-arrays.py
  ```

- **The LeetCode slug is still the sync key** between the sheet and the repo,
  and it appears both in the filename and in each file's `META["slug"]`.
- Each file is self-contained: no imports from this repo, so `class Solution`
  pastes straight back into the LeetCode editor.
- Each file carries the problem statement, the examples and the constraints
  verbatim, plus a *what the scale implies* section, the solution, and runnable
  test cases including max-constraint runs. `python <file>` runs its own tests.
- `META` is a literal dict near the top of every file. `tools/build_tracker.py`
  reads it with `ast.literal_eval` and never imports or executes a solution, so
  a half-finished file cannot break the tracker page. Full spec in
  `CONVENTIONS.md`.

## Sync rules
When Apollo finishes a problem:

1. Save the solution at
   `leetcode/<nn>-<topic-slug>/<id>-<slug>__<variant>.py`
   (`python tools/new_problem.py <slug> --topic "<Topic>" --pattern "<variant>"`
   scaffolds it with the statement and constraints already filled in).
2. Set `status` and `date_done` in the file's `META`, and put what tripped him
   up in `META["notes"]`.
3. Run `python tools/run_all.py`, then `python tools/build_tracker.py`.
4. In the sheet, find the row **by slug** (from the Problem hyperlink) and set
   `Status` = Done (or Redo if he needed hints), `Date done`, `Notes`, and
   `Repo link` = the GitHub URL of the file.
   When a problem has several files, `Repo link` points at the **primary** one
   — the file whose `META` has no `variant_of` key.
5. Refresh `tracker/tracker.csv` from the sheet and commit both together.
6. Never edit the `Progress` tab. It recalculates from the `Tracker` tab.

If the sheet and the repo disagree: a solution file with no Done row means
update the sheet. A Done row with no file means ask Apollo for the code. Do not
delete rows or files without asking.

**Access note:** the Google Sheets connector *is* available to this Claude Code
session (read verified 2026-11-12 — header row and the Topological sort block).
Writes have not been attempted yet. The separate Google Drive connector can
read the sheet as a document. No OAuth or service-account setup is needed.

**Pulling solutions from LeetCode:** Apollo's submissions can be fetched
through the Claude in Chrome extension using his logged-in session —
`leetcode.com/graphql/` with `questionSubmissionList` for the list and
`submissionDetails(submissionId:)` for the code. Pasting a submission URL into
the chat is enough. Problem statements come from the same endpoint
unauthenticated (`tools/new_problem.py`); plain web fetches of leetcode.com
return 403.

## Divergences from the original draft
Two points where this file now contradicts the draft. Both are flagged rather
than silently settled.

1. **Layout.** The draft specified `solutions/<topic-slug>/<leetcode-slug>.py`.
   The repo uses `leetcode/<nn>-<topic-slug>/<id>-<slug>__<variant>.py`,
   which is what Apollo asked for when the repo was built: grouped by data
   structure and algorithm, with the DS/algo variant in the filename. The flat
   form cannot hold two approaches to one problem, which the repo already does
   for 2050. **Decision needed** if the draft's form is still wanted; nothing
   depends on it but the sync script.
2. **Problem statements.** The draft said "do not paste problem statements".
   Apollo's instruction when building the repo was the opposite — copy the
   statement, the constraints and the test scale into each file, so a file can
   be studied without opening LeetCode. The repo does that. **Decision
   needed**; it is a one-off edit either way.

Unchanged from the draft: the slug as sync key, Python 3, the header
information in each file (URL, pattern, complexity, date), inline test cases,
the sheet structure, the sync direction, and the study plan.

## Progress log
- 2026-11-11: Sheet created with 174 problems.
- 2026-11-12: Added #175 Course Schedule III, #176 Parallel Courses II, #177
  Build a Matrix With Conditions inside the Topological sort block (now 13
  problems; total 177). Added column I `Repo link`; conditional formatting now
  covers A:I. Progress tab verified. 1 done: Longest Substring Without
  Repeating Characters (done 2026-10-27, sliding window with last-seen index).
- 2026-11-10: Repo created at `F:\Projects\interview-prep` (git initialised,
  not pushed). Topic directories, file format, `CONVENTIONS.md`, and the three
  tools. Carried over the two non-LeetCode practice files from
  `F:\Projects\code-interview` (originals left in place).
- 2026-11-10: **Parallel Courses III** (#109, `parallel-courses-iii`) done.
  Accepted submission 2192940471, 205 ms, 48 MB, pulled from LeetCode. Five
  Wrong Answers first, from summing one max per BFS level chosen by out-degree
  instead of relaxing a per-node earliest-finish time. Added a second file,
  `__kahn-flat-arrays`, that is the same algorithm on lists instead of dicts:
  2.3x faster on both max-constraint graphs, same O(n + m).
- 2026-11-12: **Course Schedule II** (#103, `course-schedule-ii`) done.
  Accepted submission 2194374824, 4 ms (beats 49.60%), 20 MB (beats 99.34%),
  first attempt. Used flat lists for the graph straight away — the 2050 lesson
  carried over, and that is where the 99th-percentile memory comes from. Tests
  validate the *ordering* rather than comparing to a literal list, since any
  valid topological order is a correct answer.
- 2026-11-12: Sheet back-filled for both. `Tracker!F104:H104` (#103) set to
  Done; `Tracker!F110:H110` (#109) set to **Redo**, retry from 2026-11-15 —
  five Wrong Answers is what Redo is for. Both carry the date and the notes
  above, and the solution file's `META["status"]` matches the sheet.
  The `__kahn-flat-arrays` variant of 2050 stays Done: it is a reference
  rewrite, not an attempt, so it is not the thing being redone.
- 2026-11-13: Repo published **public** at
  https://github.com/ZMZ-commits/interview-prep and Pages went live at
  https://zmz-commits.github.io/interview-prep/. Before the first push, the
  sheet URL and the personal/employer context were moved into the git-ignored
  `PRIVATE_CONTEXT.md` and the three commits that contained them were
  rewritten, so nothing private is in the published history. `Repo link`
  filled for #103 and #109.
  Column I `Repo link` left empty on both — nothing to link to until the repo
  is pushed. `Progress` recalculated on its own: Topological sort 2/13 (15%),
  total 3/177 (2%).
- 2026-12-09: Repo copied with full history to
  https://github.com/zemingzhang1/interview-prep (public) and Pages enabled at
  https://zemingzhang1.github.io/interview-prep/. `build_tracker.py` now
  defaults `REPO_URL` to the new repo and `docs/index.html` was rebuilt.
  Local working copy switched the same day: `origin` is now zemingzhang1.
- 2026-12-10: Sheet `Repo link` cells (rows 104 and 110) repointed to
  zemingzhang1. Old repo ZMZ-commits/interview-prep deleted, which also took
  down zmz-commits.github.io/interview-prep; the `zmz-commits` remote was
  removed from the local working copy.

## Open tasks
1. ~~Add 3 problems to Topological sort~~ — done 2026-11-12 (#175 to #177).
2. ~~Add column I `Repo link`~~ — done 2026-11-12. Fill it as problems are solved.
3. ~~Create the repo, push it, enable Pages~~ — done 2026-11-13. Public at
   ZMZ-commits/interview-prep (moved to zemingzhang1 on 2026-12-09, old repo
   deleted 2026-12-10). `build_tracker.py` now
   defaults `REPO_URL` to the repo, so the code column links to GitHub without
   setting anything.
   **The repo is public:** keep personal and employer details, and the sheet's
   URL, in `PRIVATE_CONTEXT.md` (git-ignored). The three commits that once
   held them were rewritten before the first push, so they are not in history.
4. ~~Back-fill the sheet for #109 and #103~~ — done; `Repo link` filled
   2026-11-13 (`Tracker!I104`, `Tracker!I110`), both pointing at the primary
   solution file on `main`.
5. **Set up the sync** (sheet row ↔ repo file, both directions) keyed on the
   LeetCode slug, as a script or a Claude Code skill. Sheets access is
   available, so this is no longer blocked. Should also write
   `tracker/tracker.csv`, which does not exist yet.
6. **Decide the two divergences** above (layout, problem statements).

## Study plan
**Current focus: topological sort and Kahn's algorithm** (Apollo was tested on
it before, with Course Schedule). Do in this order, writing Kahn's (in-degree
array plus queue) each time, stating complexity, and for Course Schedule also
writing the DFS version:

1. Course Schedule (`course-schedule`)
2. ~~Course Schedule II (`course-schedule-ii`)~~ — done 2026-11-12
3. Course Schedule IV (`course-schedule-iv`)
4. ~~Parallel Courses III (`parallel-courses-iii`)~~ — done 2026-11-10
5. Find All Possible Recipes from Given Supplies (`find-all-possible-recipes-from-given-supplies`)
6. Find Eventual Safe States (`find-eventual-safe-states`)
7. Minimum Height Trees (`minimum-height-trees`)
8. All Ancestors of a Node in a DAG (`all-ancestors-of-a-node-in-a-directed-acyclic-graph`)
9. Largest Color Value in a Directed Graph (`largest-color-value-in-a-directed-graph`)
10. Sort Items by Groups Respecting Dependencies (`sort-items-by-groups-respecting-dependencies`)
11. Course Schedule III (#175), Parallel Courses II (#176), Build a Matrix With
    Conditions (#177).

Note that #1 and #2 were done out of order — Parallel Courses III (plan item 4)
came first. Course Schedule I is still open, and is the one that also wants the
DFS version. Worth doing next while Kahn's is fresh: it is the same algorithm
returning a boolean instead of the order, so the DFS three-colour version is
the only new material in it.

**Then the other topics, in this order:** Graphs, Arrays and hashing, Two
pointers and sliding window, Stack, Binary search, Heaps, Greedy, Intervals,
Trees and BST, Backtracking, Dynamic programming 1D and 2D, Tries, Advanced
graphs, Math bits matrix and design, Linked list.

Pace: about 5 to 8 problems a week. Redo anything solved with hints after a few
days.

## Other context

Personal and employer-related context, and the tracker sheet's URL, live in
`PRIVATE_CONTEXT.md`, which is git-ignored and deliberately absent from this
public repository. Nothing in the workflow above depends on it.
