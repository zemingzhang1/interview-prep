"""
PRACTICE PROBLEM 1: Core Resource Tree
========================================
You are building a binary search tree (BST) where nodes are stored
implicitly (conceptually) but the values come in one at a time from
a list/array.

Rules:
- The FIRST value creates the root node. This does NOT count as an
  "insert() call" — it's just tree creation.
- For every value AFTER the first, you call insert(value) on the
  existing tree.
- Each insert() call recurses down the tree comparing the new value
  to the current node (standard BST rules: smaller -> left,
  larger/equal -> right, adjust if your variant differs).
- When insert() finally places the value in an empty spot, that
  counts as ONE insert() call — regardless of how many comparisons
  it took to get there.
- Goal: return the TOTAL number of insert() calls made after
  processing the whole array (i.e. len(values) - 1, generally —
  but the point of the exercise is to actually build the logic,
  not just subtract 1, since some variants may skip duplicates,
  count differently, or the interviewer may probe on edge cases).

Try to implement this WITHOUT looking at the "len(values)-1" shortcut
first — build the actual tree + counter logic, since that's what
they're testing.

Fill in the TODOs below.
"""

META = {
    'source': 'non-leetcode',
    'id': None,
    'title': 'Core Resource Tree (count insert() calls)',
    'slug': 'core-resource-tree',
    'url': '',
    'difficulty': 'Medium',
    'topic': 'Trees and BST',
    'pattern': 'BST insertion with a call counter',
    'status': 'In progress',
    'date_done': '',
    'time_complexity': '',
    'space_complexity': '',
    'notes': 'Recruiter-described problem, not on LeetCode. TODOs still open.',
}


class Node:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


class CoreResourceTree:
    def __init__(self):
        self.root = None
        self.insert_calls = 0

    def build(self, values):
        """
        Given a list of values, build the tree:
        - first value -> root (no insert() call, no count)
        - every value after -> self.insert(value)
        Returns self.insert_calls at the end.
        """
        if not values:
            return 0

        # TODO: create root from values[0] without counting it
        self.root = Node(values[0])  # given as example

        for v in values[1:]:
            self.insert(v)
            # TODO: call self.insert(v) here
            pass

        return self.insert_calls

    def insert(self, value):
        """
        TODO: implement standard BST insert starting from self.root.
        Increment self.insert_calls by exactly 1 when the value is
        placed (i.e. once per call to insert(), not once per
        comparison/recursion step).

        Handle the duplicate case explicitly — decide (or ask the
        interviewer) whether duplicates go left or right, and whether
        they still count as an insert() call.
        """
        cursor = self.root
        run = True

        while run:
            if cursor.value < value:
                if cursor.left != None:
                    cursor = cursor.left
                else:
                    cursor.left = Node(value)
                    self.insert_calls += 1
                    run = False
            else:
                if cursor.right != None:
                    cursor = cursor.right
                else:
                    cursor.right = Node(value)
                    self.insert_calls += 1
                    run = False
        return None

def run_tests():
    test_cases = [
        ([10], 0),
        ([10, 5, 15], 2),
        ([10, 5, 15, 3, 7, 12, 18], 6),
        ([10, 5, 5, 5], 3),   # duplicates — decide your own rule, then verify
        ([1, 2, 3, 4, 5], 4), # degenerate right-skewed tree
    ]

    for values, expected in test_cases:
        tree = CoreResourceTree()
        result = tree.build(values)
        status = "PASS" if result == expected else "FAIL"
        print(f"{status}: build({values}) -> {result} (expected {expected})")


if __name__ == "__main__":
    run_tests()