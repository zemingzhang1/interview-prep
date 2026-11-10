"""
<ID>. <TITLE>                                                      [<DIFFICULTY>]
===============================================================================
LeetCode : <URL>
Topic    : <TOPIC>
Pattern  : <PATTERN>
Tags     : <TAGS>

PROBLEM (verbatim)
-------------------------------------------------------------------------------
<PASTE THE PROBLEM STATEMENT HERE, WORD FOR WORD>

EXAMPLES
-------------------------------------------------------------------------------
Example 1:
    Input:  <...>
    Output: <...>
    Explanation: <...>

CONSTRAINTS / TEST SCALE
-------------------------------------------------------------------------------
<PASTE THE CONSTRAINTS LIST HERE>

What the scale implies:
    * <which complexity passes, which TLEs>
    * <overflow / recursion-depth / memory traps>
    * <degenerate inputs the constraints still allow>

APPROACH
-------------------------------------------------------------------------------
<The invariant or recurrence in two or three lines -- the thing you would say
out loud in an interview before writing code.>

    Time  : O(?)
    Space : O(?)
"""

META = {
    "source": "leetcode",             # "leetcode" | "non-leetcode"
    "id": 0,                          # LeetCode problem number
    "title": "",
    "slug": "",
    "url": "",
    "difficulty": "",                 # Easy | Medium | Hard
    "topic": "",                      # must match a topic in the tracker sheet
    "pattern": "",                    # the data structure / algorithm variant
    "status": "In progress",          # Not started | In progress | Done | Redo
    "date_done": "",                  # YYYY-MM-DD
    "time_complexity": "",
    "space_complexity": "",
    "notes": "",                      # what tripped you up, in your own words
}


# =============================================================================
# SOLUTION
# =============================================================================
class Solution:
    def method_name(self):
        raise NotImplementedError


# =============================================================================
# TESTS
# =============================================================================
# Each case is (name, kwargs, expected).
CASES = [
    ("example 1", {}, None),
    ("example 2", {}, None),
    # --- edge cases ---------------------------------------------------------
    ("smallest legal input", {}, None),
    ("degenerate / empty structure", {}, None),
]


def main():
    solver = Solution()
    passed = failed = 0

    print(f"{META['id']}. {META['title']}  [{META['difficulty']}]")
    print(META["url"])
    print("-" * 79)

    if not any(kwargs for _name, kwargs, _expected in CASES):
        print("stub: no test cases filled in yet")
        return 0

    for name, kwargs, expected in CASES:
        if not kwargs and expected is None:
            print(f"SKIP  {name} (not filled in)")
            continue
        got = solver.method_name(**kwargs)
        ok = got == expected
        passed += ok
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
        if not ok:
            print(f"      input    : {kwargs}")
            print(f"      expected : {expected}")
            print(f"      got      : {got}")

    print("-" * 79)
    print(f"{passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
