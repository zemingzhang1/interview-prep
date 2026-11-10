# Non-LeetCode problems

Problems that aren't on LeetCode: what a recruiter or interviewer described on
a call, take-home exercises, and company-specific variants.

- `recruiter-style/` — problems described verbatim by a recruiter or
  interviewer, written up the same way as a LeetCode problem: statement,
  constraints I was given (or inferred), my solution, tests.
- `take-home/` — larger, multi-file exercises. One directory per exercise.
- `_scratch/` — throwaway experiments. The leading underscore keeps the
  tracker and `run_all.py` out of here.

Same file format as `leetcode/` — see [../CONVENTIONS.md](../CONVENTIONS.md).
`META["source"]` is `"non-leetcode"`, `META["id"]` is `None` and
`META["url"]` is empty, so the tracker renders the title as plain text with no
outbound link. `META["topic"]` still uses one of the tracker topics, so these
problems fold into the same per-topic progress counts.
