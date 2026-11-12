"""
2050. Parallel Courses III                                               [Hard]
===============================================================================
LeetCode : https://leetcode.com/problems/parallel-courses-iii/
Topic    : Topological sort
Pattern  : Kahn's algorithm (BFS topological order) + longest-path DP on a DAG
Tags     : Array, Dynamic Programming, Graph Theory, Topological Sort,
           Directed Acyclic Graph
Acceptance at time of writing: 66.8% (130.6K accepted / 195.5K submissions)

PROBLEM (verbatim)
-------------------------------------------------------------------------------
You are given an integer `n`, which indicates that there are `n` courses
labeled from `1` to `n`. You are also given a 2D integer array `relations`
where `relations[j] = [prevCourse_j, nextCourse_j]` denotes that course
`prevCourse_j` has to be completed **before** course `nextCourse_j`
(prerequisite relationship). Furthermore, you are given a **0-indexed**
integer array `time` where `time[i]` denotes how many **months** it takes to
complete the `(i+1)th` course.

You must find the **minimum** number of months needed to complete all the
courses following these rules:

  - You may start taking a course at **any time** if the prerequisites are met.
  - **Any number of courses** can be taken at the **same time**.

Return *the **minimum** number of months needed to complete all the courses*.

Note: The test cases are generated such that it is possible to complete every
course (i.e., the graph is a directed acyclic graph).

EXAMPLES
-------------------------------------------------------------------------------
Example 1:
    Input:  n = 3, relations = [[1,3],[2,3]], time = [3,2,5]
    Output: 8
    Explanation: We start course 1 and course 2 simultaneously at month 0.
        Course 1 takes 3 months and course 2 takes 2 months to complete
        respectively. Thus, the earliest time we can start course 3 is at
        month 3, and the total time required is 3 + 5 = 8 months.

Example 2:
    Input:  n = 5, relations = [[1,5],[2,5],[3,5],[3,4],[4,5]], time = [1,2,3,4,5]
    Output: 12
    Explanation: You can start courses 1, 2, and 3 at month 0. You can
        complete them after 1, 2, and 3 months respectively. Course 4 can be
        taken only after course 3 is completed, i.e., after 3 months. It is
        completed after 3 + 4 = 7 months. Course 5 can be taken only after
        courses 1, 2, 3, and 4 have been completed, i.e., after
        max(1,2,3,7) = 7 months. Thus, the minimum time needed to complete
        all the courses is 7 + 5 = 12 months.

CONSTRAINTS / TEST SCALE
-------------------------------------------------------------------------------
    1 <= n <= 5 * 10^4
    0 <= relations.length <= min(n * (n - 1) / 2, 5 * 10^4)
    relations[j].length == 2
    1 <= prevCourse_j, nextCourse_j <= n
    prevCourse_j != nextCourse_j
    All the pairs [prevCourse_j, nextCourse_j] are unique.
    time.length == n
    1 <= time[i] <= 10^4
    The given graph is a directed acyclic graph.

What the scale implies:
    * n and m are both up to 5*10^4, so an O(n + m) sweep is what is expected;
      anything O(n * m) or O(n^2) will TLE.
    * Worst-case answer is 5*10^4 * 10^4 = 5*10^8. Fine in Python; fits in a
      signed 32-bit int only with room to spare, worth a thought in C++/Java.
    * A chain of 5*10^4 nodes means a *recursive* DFS blows CPython's default
      recursion limit (1000). Either stay iterative (Kahn, below) or raise the
      limit. This is the most common way an otherwise-correct solution fails.
    * relations.length may be 0: every course is independent, so the answer is
      simply max(time).

APPROACH
-------------------------------------------------------------------------------
Let finish[v] = the earliest month course v can be finished.

A course can start only once every prerequisite has finished, so:

    start[v]  = max(finish[u] for every edge u -> v)   (0 if v has no prereqs)
    finish[v] = start[v] + time[v]

That recurrence is a longest path in a weighted DAG, which is well defined
precisely because the graph is acyclic. Process nodes in topological order
(Kahn / BFS on in-degrees) so that every prerequisite of v is already final by
the time v is popped, relaxing each outgoing edge on the way. The answer is
max(finish).

    Time  : O(n + m) -- one pass to build the graph, one pass over the queue
    Space : O(n + m) -- adjacency list + in-degree + finish arrays

Iterative throughout, so the 5*10^4-long chain is safe.

MY SUBMISSION
-------------------------------------------------------------------------------
Accepted 2026-11-10, 205 ms (beats 9.07%), 48 MB (beats 35.57%).
Submission 2192940471. adjList[node] = [indegree, [neighbours]].

What I got wrong first (five Wrong Answers before this one):
    I walked the DAG **level by level** and added one number per level to a
    running `total_time` -- the time of the course in that level with the most
    outgoing edges, breaking ties by the longer course:

        for cur in curLevel:
            if adjList[cur][2] > maxEdge:      # out-degree
                maxEdge, maxTime = adjList[cur][2], time[cur - 1]
        total_time += maxTime

    Two things wrong with that:
      1. Out-degree has nothing to do with the critical path. A course with
         many successors is not necessarily the one that delays them.
      2. A level does not have a single cost. Courses inside one level finish
         at different times, and a course in the next level waits only on its
         own prerequisites -- not on every course of the previous level. Summing
         a maximum per level answers a different question.

    The fix is to stop thinking in levels and keep an earliest-finish time per
    *node*, relaxing it along each edge:

        finish[nxt] = max(finish[nxt], finish[cur] + time[nxt - 1])

    and to return max(finish.values()) rather than a running sum. The BFS
    queue is then only there to guarantee topological order -- it is not the
    unit of accounting.

Speed note for a reread: 205 ms is correct but on the slow side (beats 9%).
The algorithm is already O(n + m); the overhead is the dict-of-lists graph.
Course labels are 1..n -- dense contiguous ints, the one case where a dict
buys nothing over a list indexed 0..n.

    2050-parallel-courses-iii__kahn-flat-arrays.py

is this same traversal with `adj = [[] for _ in range(n + 1)]`, `indegree =
[0] * (n + 1)` and `finish = [0] * (n + 1)`, and it benchmarks the two side by
side in one process: about 2.3x faster on both max-constraint graphs (11.8 ms
vs 27.4 ms on the deep chain), with nothing else changed.
"""

from collections import deque
from typing import List  # LeetCode pre-imports this; needed to run standalone

META = {
    "source": "leetcode",
    "id": 2050,
    "title": "Parallel Courses III",
    "slug": "parallel-courses-iii",
    "url": "https://leetcode.com/problems/parallel-courses-iii/",
    "difficulty": "Hard",
    "topic": "Topological sort",
    "pattern": "Kahn's algorithm + longest-path DP on a DAG",
    "status": "Redo",  # five WAs before the Accept -- retry from 2026-11-15
    "date_done": "2026-11-10",
    "redo_after": "2026-11-15",
    "time_complexity": "O(n + m)",
    "space_complexity": "O(n + m)",
    "runtime": "205 ms (beats 9.07%)",
    "memory": "48 MB (beats 35.57%)",
    "submission_id": 2192940471,
    "attempts": "5 Wrong Answers + 2 Runtime Errors before the first Accepted",
    "notes": (
        "Five WAs from summing one max per BFS level, picking the course with "
        "the most outgoing edges. Levels are not the unit of accounting: keep "
        "finish[v] = max(finish[v], finish[u] + time[v]) per node and return "
        "max(finish), with the queue only enforcing topological order."
    ),
}


# =============================================================================
# SOLUTION
#
# My accepted submission (2192940471, 2026-11-10), verbatim. The only change
# is that its `from collections import deque` moved to the top of this file.
# =============================================================================

# Initialize the queue


class Solution:
    def convertAdjList(self, n, relations: list[list[int]]) -> dict[int : List[int]]:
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

    def minimumTime(self, n: int, relations: list[list[int]], time: list[int]) -> int:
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


# =============================================================================
# TESTS
# =============================================================================
# Each case is (name, kwargs, expected).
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
    """Worst-case depth: 1 -> 2 -> ... -> n. Catches recursion-limit blowups."""
    relations = [[i, i + 1] for i in range(1, n)]
    time = [1] * n
    return {"n": n, "relations": relations, "time": time}, n


def _stress_wide(n=50_000, m=50_000):
    """Worst-case breadth: m edges fanning into the last node."""
    relations = [[i, n] for i in range(1, min(m, n - 1) + 1)]
    time = [1] * (n - 1) + [10_000]
    return {"n": n, "relations": relations, "time": time}, 10_001


def main():
    import time as _time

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
    print("Max-constraint runs (n = 5*10^4, m ~ 5*10^4):")
    for label, build in (("deep chain", _stress_chain), ("wide fan-in", _stress_wide)):
        kwargs, expected = build()
        t0 = _time.perf_counter()
        got = solver.minimumTime(**kwargs)
        elapsed = (_time.perf_counter() - t0) * 1000
        ok = got == expected
        passed += ok
        failed += not ok
        print(
            f"{'PASS' if ok else 'FAIL'}  {label:<12} {elapsed:7.1f} ms   "
            f"expected {expected}, got {got}"
        )

    print("-" * 79)
    print(f"{passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
