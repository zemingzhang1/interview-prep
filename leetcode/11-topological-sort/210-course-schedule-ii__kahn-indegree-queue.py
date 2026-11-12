"""
210. Course Schedule II                                               [Medium]
===============================================================================
LeetCode : https://leetcode.com/problems/course-schedule-ii/
Topic    : Topological sort
Pattern  : Kahn's algorithm -- in-degree array + queue, emitting the order
Tags     : Depth-First Search, Breadth-First Search, Graph Theory,
           Topological Sort

PROBLEM (verbatim)
-------------------------------------------------------------------------------
There are a total of `numCourses` courses you have to take, labeled from `0` to
`numCourses - 1`. You are given an array `prerequisites` where
`prerequisites[i] = [a_i, b_i]` indicates that you **must** take course `b_i`
first if you want to take course `a_i`.

  - For example, the pair `[0, 1]`, indicates that to take course `0` you have
    to first take course `1`.

Return *the ordering of courses you should take to finish all courses*. If
there are many valid answers, return **any** of them. If it is impossible to
finish all courses, return **an empty array**.

EXAMPLES
-------------------------------------------------------------------------------
Example 1:
    Input:  numCourses = 2, prerequisites = [[1,0]]
    Output: [0,1]
    Explanation: There are a total of 2 courses to take. To take course 1 you
        should have finished course 0. So the correct course order is [0,1].

Example 2:
    Input:  numCourses = 4, prerequisites = [[1,0],[2,0],[3,1],[3,2]]
    Output: [0,2,1,3]
    Explanation: There are a total of 4 courses to take. To take course 3 you
        should have finished both courses 1 and 2. Both courses 1 and 2 should
        be taken after you finished course 0. So one correct course order is
        [0,1,2,3]. Another correct ordering is [0,2,1,3].

Example 3:
    Input:  numCourses = 1, prerequisites = []
    Output: [0]

CONSTRAINTS / TEST SCALE
-------------------------------------------------------------------------------
    1 <= numCourses <= 2000
    0 <= prerequisites.length <= numCourses * (numCourses - 1)
    prerequisites[i].length == 2
    0 <= a_i, b_i < numCourses
    a_i != b_i
    All the pairs [a_i, b_i] are distinct.

What the scale implies:
    * Nodes are tiny (2000) but edges are not: numCourses * (numCourses - 1) is
      just under 4*10^6, and a complete DAG on 2000 nodes already carries
      ~2*10^6 edges. E dominates V by three orders of magnitude, so the cost is
      the edge sweep and O(V + E) is the target. Anything per-edge-pair -- a
      reachability matrix, re-scanning `prerequisites` inside the loop -- is
      O(V*E) and dies.
    * Courses are labelled 0..numCourses-1: dense contiguous ints, so the graph
      belongs in lists, not dicts (see 2050 in this directory for how much that
      costs).
    * numCourses can reach 2000 while CPython's recursion limit is 1000, so a
      *recursive* DFS topological sort overflows on a 2000-course chain. Kahn
      is iterative and has no such ceiling. Worth remembering before writing
      the DFS version of Course Schedule I.
    * prerequisites may be empty: every course is independent and any
      permutation of 0..n-1 is a correct answer.
    * The graph need not be connected, and need not be a DAG at all -- a cycle
      is the "return []" case, and detecting it is the whole point.

APPROACH
-------------------------------------------------------------------------------
Kahn's algorithm. Build the adjacency list and the in-degree array, seed a
queue with every course whose in-degree is 0, and repeatedly pop a course,
append it to the output, and decrement the in-degree of each successor, pushing
any that reach 0.

The cycle check falls out for free: count what was emitted.

    len(order) == numCourses  ->  a full topological order, return it
    len(order) <  numCourses  ->  a cycle swallowed the rest, return []

(My own write-up of why that test is sound is preserved at the bottom of the
solution below, as I wrote it in the submission.)

    Time  : O(V + E)
    Space : O(V + E)

MY SUBMISSION
-------------------------------------------------------------------------------
Accepted 2026-11-12, 4 ms (beats 49.60%), 20 MB (beats 99.34%).
Submission 2194374824.

Carried the lesson over from 2050: `adjList` and `degList` are plain lists
indexed by course number rather than dicts keyed by it, which is where the
99th-percentile memory comes from.

A NOTE ON THE TESTS
-------------------------------------------------------------------------------
"If there are many valid answers, return any of them" means the tests cannot
compare against a literal list -- [0,1,2,3] and [0,2,1,3] are both right, and
which one comes out depends on the order courses were pushed. So the expected
value here is the sentinel ANY_VALID_ORDER, and `_is_valid_order()` checks the
three things that actually define a correct answer:

    1. it is a permutation of 0..numCourses-1 (nothing missing, nothing twice)
    2. every prerequisite appears before the course that needs it
    3. an impossible input returns exactly []

That is a better test than equality anyway: it would still pass if I swapped
the queue for a stack or a heap, and it fails for the right reason when the
ordering is genuinely wrong.
"""

from collections import deque

META = {
    "source": "leetcode",
    "id": 210,
    "title": "Course Schedule II",
    "slug": "course-schedule-ii",
    "url": "https://leetcode.com/problems/course-schedule-ii/",
    "difficulty": "Medium",
    "topic": "Topological sort",
    "pattern": "Kahn's algorithm (in-degree array + queue)",
    "status": "Done",
    "date_done": "2026-11-12",
    "time_complexity": "O(V + E)",
    "space_complexity": "O(V + E)",
    "runtime": "4 ms (beats 49.60%)",
    "memory": "20 MB (beats 99.34%)",
    "submission_id": 2194374824,
    "notes": (
        "Kahn, emitting nodes as they leave the queue; len(order) < numCourses "
        "means a cycle, so return []. Used flat lists for the graph after 2050 "
        "- hence 99th-percentile memory. Note numCourses can be 2000 while "
        "CPython's recursion limit is 1000, so the DFS version needs care."
    ),
}


# =============================================================================
# SOLUTION
#
# My accepted submission (2194374824, 2026-11-12), verbatim -- including the
# write-up I left at the bottom of it.
# =============================================================================
class Solution:
    def findOrder(self, numCourses: int, prerequisites: list[list[int]]) -> list[int]:

        adjList = [[] for i in range(0,numCourses)]
        degList = [0 for i in range(0,numCourses)]

        for i in prerequisites:
            nxt = i[0]
            prev = i[1]

            adjList[prev].append(nxt)
            degList[nxt] += 1

        q = deque()

        for cN, deg in enumerate(degList):
            if deg == 0:
                q.append(cN)

        tO = []

        while q:
            cur = q.popleft()
            tO.append(cur)

            edge = adjList[cur]

            for i in edge:
                degList[i] -= 1
                if degList[i] ==0:
                    q.append(i)


        return tO if len(tO) == numCourses else []

        """
        Why a cycle makes len(tO) < numCourses

        Core idea: a node only enters the queue when its in-degree hits 0, meaning all its prerequisites are already done.

        In a cycle, every node has a prerequisite that is also in the cycle:

        0 → 1 → 2 → 1   (1 and 2 form a cycle)
        Course 0 has in-degree 0, so it's processed. That lowers 1's in-degree from 2 to 1.
        Course 1 still waits on 2 (in-degree 1).
        Course 2 still waits on 1 (in-degree 1).
        Each is waiting for the other, so neither ever reaches 0 and neither enters the queue.

        The queue empties with tO = [0], and 1 != 3. That gap means a cycle.

        Why it's reliable (both directions):

        No cycle: a DAG always has at least one node with in-degree 0. Removing it creates another, and so on, so every node eventually gets processed and len(tO) == numCourses.
        Cycle: the cycle's nodes can never be processed, so len(tO) < numCourses.

        Why [] and not a partial order: the problem says that if you can't finish all courses, return an empty array. A partial tO isn't a valid full order.
        """


# =============================================================================
# TESTS
# =============================================================================
ANY_VALID_ORDER = "<any valid topological order>"


def _is_valid_order(order, numCourses, prerequisites):
    """True if `order` is a complete topological order of the given graph."""
    if sorted(order) != list(range(numCourses)):
        return False, "not a permutation of 0..numCourses-1"
    position = {course: i for i, course in enumerate(order)}
    for nxt, prev in prerequisites:
        if position[prev] > position[nxt]:
            return False, f"course {prev} must come before {nxt}"
    return True, ""


# Each case is (name, kwargs, expected); expected is ANY_VALID_ORDER when any
# topological order is acceptable, or a literal (only [] is ever literal here).
CASES = [
    (
        "example 1",
        {"numCourses": 2, "prerequisites": [[1, 0]]},
        ANY_VALID_ORDER,
    ),
    (
        "example 2",
        {"numCourses": 4, "prerequisites": [[1, 0], [2, 0], [3, 1], [3, 2]]},
        ANY_VALID_ORDER,
    ),
    (
        "example 3 -- one course, no prerequisites",
        {"numCourses": 1, "prerequisites": []},
        ANY_VALID_ORDER,
    ),
    # --- the impossible cases -----------------------------------------------
    (
        "two-course cycle -> []",
        {"numCourses": 2, "prerequisites": [[1, 0], [0, 1]]},
        [],
    ),
    (
        "cycle buried in a larger graph -> []",
        {"numCourses": 5, "prerequisites": [[1, 0], [2, 1], [3, 2], [1, 3], [4, 0]]},
        [],
    ),
    (
        "self-contained cycle, rest of the graph fine -> []",
        {"numCourses": 6, "prerequisites": [[1, 0], [3, 2], [2, 3], [5, 4]]},
        [],
    ),
    # --- edge cases ---------------------------------------------------------
    (
        "no prerequisites at all -> any permutation",
        {"numCourses": 5, "prerequisites": []},
        ANY_VALID_ORDER,
    ),
    (
        "pure chain -> exactly one valid order",
        {"numCourses": 4, "prerequisites": [[1, 0], [2, 1], [3, 2]]},
        ANY_VALID_ORDER,
    ),
    (
        "disconnected components",
        {"numCourses": 6, "prerequisites": [[1, 0], [3, 2], [5, 4]]},
        ANY_VALID_ORDER,
    ),
    (
        "diamond -- both middle orderings are correct",
        {"numCourses": 4, "prerequisites": [[1, 0], [2, 0], [3, 1], [3, 2]]},
        ANY_VALID_ORDER,
    ),
    (
        "one course depending on many",
        {"numCourses": 5, "prerequisites": [[4, 0], [4, 1], [4, 2], [4, 3]]},
        ANY_VALID_ORDER,
    ),
]


def _stress_chain(n=2000):
    """Deepest legal graph: 0 -> 1 -> ... -> n-1, the case a recursive DFS
    cannot survive (n = 2000 against a recursion limit of 1000)."""
    prerequisites = [[i + 1, i] for i in range(n - 1)]
    return {"numCourses": n, "prerequisites": prerequisites}


def _stress_dense(n=1000):
    """Complete DAG on n nodes: every i -> j with i < j, ~n^2/2 edges.
    The true maximum is n = 2000 (~2*10^6 edges); 1000 keeps the test quick
    while still being edge-dominated."""
    prerequisites = [[j, i] for i in range(n) for j in range(i + 1, n)]
    return {"numCourses": n, "prerequisites": prerequisites}


def main():
    import time as _time

    solver = Solution()
    passed = failed = 0

    print(f"{META['id']}. {META['title']}  [{META['difficulty']}]")
    print(META["url"])
    print("-" * 79)

    for name, kwargs, expected in CASES:
        got = solver.findOrder(**kwargs)
        if expected is ANY_VALID_ORDER:
            ok, why = _is_valid_order(got, kwargs["numCourses"], kwargs["prerequisites"])
        else:
            ok, why = got == expected, f"expected {expected}"
        passed += ok
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
        if not ok:
            print(f"      input    : {kwargs}")
            print(f"      got      : {got}")
            print(f"      problem  : {why}")

    print("-" * 79)
    print("Max-constraint runs:")
    for label, build, n in (
        ("deep chain", _stress_chain, 2000),
        ("dense DAG", _stress_dense, 1000),
    ):
        kwargs = build()
        edges = len(kwargs["prerequisites"])
        t0 = _time.perf_counter()
        got = solver.findOrder(**kwargs)
        elapsed = (_time.perf_counter() - t0) * 1000
        ok, why = _is_valid_order(got, kwargs["numCourses"], kwargs["prerequisites"])
        passed += ok
        failed += not ok
        print(
            f"{'PASS' if ok else 'FAIL'}  {label:<11} V={n:<5} E={edges:<8} "
            f"{elapsed:7.1f} ms   {why}"
        )

    print("-" * 79)
    print(f"{passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
