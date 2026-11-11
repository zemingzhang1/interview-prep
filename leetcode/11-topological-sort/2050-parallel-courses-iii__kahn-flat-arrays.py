"""
2050. Parallel Courses III -- flat-array variant                         [Hard]
===============================================================================
LeetCode : https://leetcode.com/problems/parallel-courses-iii/
Topic    : Topological sort
Pattern  : Kahn's algorithm + longest-path DP, on flat lists instead of dicts
Variant of: 2050-parallel-courses-iii__topological-sort-longest-path-dp.py

WHY THIS FILE EXISTS
-------------------------------------------------------------------------------
My accepted submission is in the file above and is already O(n + m). It ran in
205 ms, beating 9% -- the complexity was never the problem, the *constant* was.
It stores the graph as

    adjList = {node: [indegree, [neighbours]]}   # dict, hashing on every touch
    finish  = {i: 0 for i in range(n + 1)}       # dict, same

Courses are labelled 1..n -- dense, contiguous integers. That is exactly the
case where a dict buys nothing: every lookup hashes an int, chases a bucket and
pays for a resize as the dict grows, where a list indexes straight into memory.
This file is the same algorithm with the same test cases, changing only the
containers:

    adj      = [[] for _ in range(n + 1)]
    indegree = [0] * (n + 1)
    finish   = [0] * (n + 1)

Everything else -- seeding the queue with the in-degree-zero courses, relaxing
finish along each edge, returning the max -- is unchanged. The point is to feel
how much of a "slow" runtime can be container choice rather than approach, so
that next time the instinct is to reach for a list when the keys are 0..n.

Measured by `main()` on the two max-constraint graphs, best of 3, both versions
in the same process so the numbers come from this machine rather than from
LeetCode's queue (CPython 3.11, 2026-11-10):

    deep chain    lists 11.8 ms   dicts 27.4 ms   2.33x
    wide fan-in   lists 12.4 ms   dicts 28.4 ms   2.29x

So roughly 2.3x, from nothing but the container choice -- same traversal, same
number of edge relaxations, same O(n + m). Rerun it rather than trusting those
numbers; they move with the machine.

THE PROBLEM
-------------------------------------------------------------------------------
Full statement, examples and constraints live in the main file for this
problem, next to my submission:

    2050-parallel-courses-iii__topological-sort-longest-path-dp.py

In one line: given a DAG of n courses with per-course durations, any number of
courses may run at once, so the answer is the longest weighted path --
finish[v] = max(finish[prereqs]) + time[v], read in topological order.

    Time  : O(n + m)
    Space : O(n + m)
"""

from collections import deque

META = {
    "source": "leetcode",
    "id": 2050,
    "title": "Parallel Courses III (flat-array variant)",
    "slug": "parallel-courses-iii",
    "url": "https://leetcode.com/problems/parallel-courses-iii/",
    "difficulty": "Hard",
    "topic": "Topological sort",
    "pattern": "Kahn's algorithm on flat lists (same complexity, no hashing)",
    "status": "Done",
    "date_done": "2026-11-10",
    "time_complexity": "O(n + m)",
    "space_complexity": "O(n + m)",
    "variant_of": "2050-parallel-courses-iii__topological-sort-longest-path-dp.py",
    "notes": (
        "Not a submission -- the same algorithm as my accepted solution with "
        "lists instead of dicts, to show how much of the 205 ms was hashing. "
        "Labels are 1..n, so a list indexes directly where a dict must hash."
    ),
}


# =============================================================================
# SOLUTION
# =============================================================================
class Solution:
    def minimumTime(self, n: int, relations: list[list[int]], time: list[int]) -> int:
        # Courses are 1-indexed in the input; leave slot 0 unused so the code
        # reads the same way the problem statement does.
        adj = [[] for _ in range(n + 1)]
        indegree = [0] * (n + 1)

        for prev, nxt in relations:
            adj[prev].append(nxt)
            indegree[nxt] += 1

        # finish[v] is only final once v has been popped from the queue.
        finish = [0] * (n + 1)
        queue = deque()

        for course in range(1, n + 1):
            if indegree[course] == 0:
                finish[course] = time[course - 1]  # nothing to wait for
                queue.append(course)

        while queue:
            course = queue.popleft()
            for nxt in adj[course]:
                # Relax: nxt cannot finish before this prerequisite does.
                candidate = finish[course] + time[nxt - 1]
                if candidate > finish[nxt]:
                    finish[nxt] = candidate
                indegree[nxt] -= 1
                if indegree[nxt] == 0:
                    queue.append(nxt)

        return max(finish)


# =============================================================================
# TESTS
# =============================================================================
# Same cases as the main file, so the two are directly comparable.
CASES = [
    (
        "example 1",
        {"n": 3, "relations": [[1, 3], [2, 3]], "time": [3, 2, 5]},
        8,
    ),
    (
        "example 2",
        {
            "n": 5,
            "relations": [[1, 5], [2, 5], [3, 5], [3, 4], [4, 5]],
            "time": [1, 2, 3, 4, 5],
        },
        12,
    ),
    # --- edge cases ---------------------------------------------------------
    (
        "single course, no relations",
        {"n": 1, "relations": [], "time": [7]},
        7,
    ),
    (
        "no relations at all -> all in parallel -> max(time)",
        {"n": 4, "relations": [], "time": [4, 9, 2, 6]},
        9,
    ),
    (
        "pure chain -> sum(time)",
        {"n": 4, "relations": [[1, 2], [2, 3], [3, 4]], "time": [1, 2, 3, 4]},
        10,
    ),
    (
        "diamond -> longest branch wins",
        {"n": 4, "relations": [[1, 2], [1, 3], [2, 4], [3, 4]], "time": [1, 10, 2, 1]},
        12,
    ),
    (
        "two disconnected components -> slower component wins",
        {"n": 4, "relations": [[1, 2], [3, 4]], "time": [1, 1, 5, 5]},
        10,
    ),
    (
        "a slow prerequisite does not delay an independent course",
        {"n": 3, "relations": [[1, 2]], "time": [100, 1, 3]},
        101,
    ),
]


def _stress_chain(n=50_000):
    """Worst-case depth: 1 -> 2 -> ... -> n."""
    relations = [[i, i + 1] for i in range(1, n)]
    time = [1] * n
    return {"n": n, "relations": relations, "time": time}, n


def _stress_wide(n=50_000, m=50_000):
    """Worst-case breadth: m edges fanning into the last node."""
    relations = [[i, n] for i in range(1, min(m, n - 1) + 1)]
    time = [1] * (n - 1) + [10_000]
    return {"n": n, "relations": relations, "time": time}, 10_001


# =============================================================================
# BENCHMARK
#
# A copy of my submitted dict-based solution, here only so the two can be timed
# in the same process on the same inputs. The file that counts as my answer is
# 2050-parallel-courses-iii__topological-sort-longest-path-dp.py -- if I change
# the submission, this copy is stale and the comparison is meaningless.
# =============================================================================
class _SubmittedDictVersion:
    def convertAdjList(self, n, relations):
        adjList = {}
        for i in relations:
            prev = i[0]
            next = i[1]

            if prev in adjList:
                adjList[prev][1].append(next)
                if next not in adjList:
                    adjList[next] = [1, []]
                else:
                    adjList[next][0] += 1
            else:
                adjList[prev] = [0, [next]]
                if next not in adjList:
                    adjList[next] = [1, []]
                else:
                    adjList[next][0] += 1

        for i in range(1, n + 1):
            if i not in adjList:
                adjList[i] = [0, []]

        return adjList

    def minimumTime(self, n, relations, time):
        q = deque()
        adjList = self.convertAdjList(n, relations)
        finish = {i: 0 for i in range(0, n + 1)}

        for i in adjList:
            if adjList[i][0] == 0:
                q.append(i)
                finish[i] = time[i - 1]

        while q:
            cur = q.popleft()

            for nxt in adjList[cur][1]:
                adjList[nxt][0] -= 1
                finish[nxt] = max(finish[nxt], finish[cur] + time[nxt - 1])
                if adjList[nxt][0] == 0:
                    q.append(nxt)

        return max(finish.values())


def _best_of(solver, kwargs, repeats=3):
    import time as _time

    best = float("inf")
    result = None
    for _ in range(repeats):
        t0 = _time.perf_counter()
        result = solver.minimumTime(**kwargs)
        best = min(best, (_time.perf_counter() - t0) * 1000)
    return best, result


def main():
    solver = Solution()
    passed = failed = 0

    print(f"{META['id']}. {META['title']}  [{META['difficulty']}]")
    print(META["url"])
    print("-" * 79)

    for name, kwargs, expected in CASES:
        got = solver.minimumTime(**kwargs)
        ok = got == expected
        passed += ok
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
        if not ok:
            print(f"      input    : {kwargs}")
            print(f"      expected : {expected}")
            print(f"      got      : {got}")

    print("-" * 79)
    print("Lists vs dicts on the max-constraint graphs (best of 3):")
    print(f"{'':<14}{'lists':>10}{'dicts':>10}{'':>6}")

    submitted = _SubmittedDictVersion()
    for label, build in (("deep chain", _stress_chain), ("wide fan-in", _stress_wide)):
        kwargs, expected = build()
        fast_ms, fast_got = _best_of(solver, kwargs)
        slow_ms, slow_got = _best_of(submitted, kwargs)

        ok = fast_got == expected == slow_got
        passed += ok
        failed += not ok
        speedup = slow_ms / fast_ms if fast_ms else float("nan")
        print(
            f"{'PASS' if ok else 'FAIL'}  {label:<8}"
            f"{fast_ms:9.1f}ms{slow_ms:9.1f}ms   {speedup:.2f}x faster"
        )
        if not ok:
            print(f"      expected {expected}, lists {fast_got}, dicts {slow_got}")

    print("-" * 79)
    print(f"{passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
