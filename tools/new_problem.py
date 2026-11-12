"""Scaffold a new solution file from a LeetCode slug.

    python tools/new_problem.py parallel-courses-iii --topic "Topological sort" \
        --pattern "Kahn's algorithm + longest-path DP on a DAG"

Pulls the title, number, difficulty, tags, the problem statement and the
constraints from LeetCode's public GraphQL endpoint, converts the HTML to
plain text, and writes

    leetcode/<nn>-<topic-dir>/<id>-<slug>__<pattern-slug>.py

with the statement and constraints already in the docstring, META filled in,
and the example test cases pre-loaded as CASES entries you can complete. Then
paste your own solution into the Solution class.

Nothing is sent anywhere: it is one read-only HTTP POST to leetcode.com.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
import textwrap
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
GRAPHQL = "https://leetcode.com/graphql"

# Topic name (as used in the tracker sheet) -> directory under leetcode/
TOPIC_DIRS = {
    "Arrays and hashing": "01-arrays-and-hashing",
    "Two pointers and sliding window": "02-two-pointers-and-sliding-window",
    "Stack": "03-stack",
    "Binary search": "04-binary-search",
    "Linked list": "05-linked-list",
    "Trees and BST": "06-trees-and-bst",
    "Tries": "07-tries",
    "Heaps": "08-heaps",
    "Backtracking": "09-backtracking",
    "Graphs": "10-graphs",
    "Topological sort": "11-topological-sort",
    "Advanced graphs": "12-advanced-graphs",
    "Dynamic programming 1D": "13-dynamic-programming-1d",
    "Dynamic programming 2D": "14-dynamic-programming-2d",
    "Greedy": "15-greedy",
    "Intervals": "16-intervals",
    "Math, bits, matrix and design": "17-math-bits-matrix-and-design",
}

QUERY = """
query q($titleSlug: String!) {
  question(titleSlug: $titleSlug) {
    questionFrontendId
    title
    difficulty
    content
    exampleTestcases
    topicTags { name }
    codeSnippets { lang code }
  }
}
"""


def fetch(slug: str) -> dict:
    body = json.dumps({"query": QUERY, "variables": {"titleSlug": slug}}).encode()
    req = urllib.request.Request(
        GRAPHQL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0",
            "Referer": f"https://leetcode.com/problems/{slug}/",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    question = (payload.get("data") or {}).get("question")
    if not question:
        raise SystemExit(f"No such problem: {slug}\n{json.dumps(payload)[:400]}")
    return question


def html_to_text(raw: str) -> str:
    """Flatten LeetCode's HTML description into readable plain text."""
    text = raw
    text = re.sub(r"<sup>(.*?)</sup>", r"^\1", text, flags=re.S)
    text = re.sub(r"<sub>(.*?)</sub>", r"_\1", text, flags=re.S)
    text = re.sub(r"<code>(.*?)</code>", r"`\1`", text, flags=re.S)
    text = re.sub(r"<strong[^>]*>(.*?)</strong>", r"**\1**", text, flags=re.S)
    text = re.sub(r"<em>(.*?)</em>", r"*\1*", text, flags=re.S)
    text = re.sub(r"<li>", "  - ", text)
    text = re.sub(r"</li>", "\n", text)
    text = re.sub(r"<img[^>]*>", "[figure on leetcode.com]", text)
    text = re.sub(r"</p>|<br\s*/?>|</pre>|</ul>|</ol>", "\n", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    text = text.replace("\xa0", " ")
    text = re.sub(r"^\t+", "", text, flags=re.M)  # nested <ul> indentation
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return "\n".join(line.rstrip() for line in text.strip().splitlines())


def wrap_paragraphs(text: str, width: int = 79) -> str:
    """Wrap prose to `width`, leaving list items and short lines alone."""
    out = []
    for line in text.splitlines():
        stripped = line.strip()
        if len(line) <= width or not stripped:
            out.append(line)
            continue
        if stripped.startswith("- "):
            out.extend(textwrap.wrap(stripped, width=width,
                                     initial_indent="  ", subsequent_indent="    "))
        else:
            out.extend(textwrap.wrap(line, width=width, break_long_words=False,
                                     break_on_hyphens=False))
    return "\n".join(out)


def split_sections(text: str) -> tuple[str, str, str]:
    """Return (description, examples, constraints)."""
    constraints = ""
    m = re.search(r"\*\*Constraints:\*\*", text)
    if m:
        constraints = text[m.end():].strip()
        text = text[: m.start()].strip()

    examples = ""
    m = re.search(r"\*\*Example 1:?\*\*", text)
    if m:
        examples = text[m.start():].strip()
        text = text[: m.start()].strip()

    return text, examples, constraints


def indent(text: str, pad: str = "    ") -> str:
    return "\n".join(pad + line if line else "" for line in text.splitlines())


def slugify(value: str) -> str:
    value = re.sub(r"[^a-z0-9]+", "-", value.lower())
    return value.strip("-")


def build(question: dict, topic: str, pattern: str, slug: str) -> str:
    qid = question["questionFrontendId"]
    title = question["title"]
    difficulty = question["difficulty"]
    tags = ", ".join(t["name"] for t in question.get("topicTags") or [])
    url = f"https://leetcode.com/problems/{slug}/"
    description, examples, constraints = split_sections(html_to_text(question["content"]))
    description = wrap_paragraphs(description)

    # Best guess at the method name from the Python3 stub.
    method = "solve"
    for snippet in question.get("codeSnippets") or []:
        if snippet["lang"] == "Python3":
            m = re.search(r"def\s+(\w+)\s*\(", snippet["code"])
            if m:
                method = m.group(1)
            stub = snippet["code"].strip()
            break
    else:
        stub = f"class Solution:\n    def {method}(self):"

    raw_cases = (question.get("exampleTestcases") or "").strip()
    cases_comment = indent(raw_cases, "    # ") if raw_cases else "    # (none returned)"

    header = f"{qid}. {title}"
    rule = "=" * 79

    return f'''"""
{header}{" " * max(1, 72 - len(header) - len(difficulty))}[{difficulty}]
{rule}
LeetCode : {url}
Topic    : {topic}
Pattern  : {pattern}
Tags     : {tags}

PROBLEM (verbatim)
{"-" * 79}
{description}

EXAMPLES
{"-" * 79}
{examples or "<see leetcode>"}

CONSTRAINTS / TEST SCALE
{"-" * 79}
{constraints or "<see leetcode>"}

What the scale implies:
    * TODO which complexity passes, which TLEs
    * TODO overflow / recursion-depth / memory traps
    * TODO degenerate inputs the constraints still allow

APPROACH
{"-" * 79}
TODO: the invariant or recurrence in two or three lines -- what you would say
out loud before writing any code.

    Time  : O(?)
    Space : O(?)
"""

META = {{
    "source": "leetcode",
    "id": {qid},
    "title": {title!r},
    "slug": {slug!r},
    "url": {url!r},
    "difficulty": {difficulty!r},
    "topic": {topic!r},
    "pattern": {pattern!r},
    "status": "In progress",
    "date_done": "",
    "time_complexity": "",
    "space_complexity": "",
    "notes": "",
}}


# {rule[:77]}
# SOLUTION
# {rule[:77]}
{stub}
        raise NotImplementedError


# {rule[:77]}
# TESTS
# {rule[:77]}
# LeetCode's raw example input, one argument per line:
{cases_comment}
#
# Each case is (name, kwargs, expected).
CASES = [
    ("example 1", {{}}, None),
    ("example 2", {{}}, None),
    # --- edge cases ---------------------------------------------------------
    ("smallest legal input", {{}}, None),
]


def main():
    solver = Solution()
    passed = failed = 0

    print(f"{{META['id']}}. {{META['title']}}  [{{META['difficulty']}}]")
    print(META["url"])
    print("-" * 79)

    if not any(kwargs for _name, kwargs, _expected in CASES):
        print("stub: no test cases filled in yet")
        return 0

    for name, kwargs, expected in CASES:
        if not kwargs and expected is None:
            print(f"SKIP  {{name}} (not filled in)")
            continue
        got = solver.{method}(**kwargs)
        ok = got == expected
        passed += ok
        failed += not ok
        print(f"{{'PASS' if ok else 'FAIL'}}  {{name}}")
        if not ok:
            print(f"      input    : {{kwargs}}")
            print(f"      expected : {{expected}}")
            print(f"      got      : {{got}}")

    print("-" * 79)
    print(f"{{passed}} passed, {{failed}} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
'''


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slug", help="LeetCode slug, e.g. parallel-courses-iii")
    parser.add_argument("--topic", required=True, choices=sorted(TOPIC_DIRS),
                        metavar="TOPIC", help="one of: " + "; ".join(sorted(TOPIC_DIRS)))
    parser.add_argument("--pattern", default="TODO",
                        help="the data structure / algorithm variant")
    parser.add_argument("--force", action="store_true", help="overwrite an existing file")
    args = parser.parse_args()

    slug = args.slug.strip().strip("/").split("/")[-1]
    question = fetch(slug)

    pattern_slug = slugify(args.pattern) if args.pattern != "TODO" else "todo"
    filename = f"{question['questionFrontendId']}-{slug}__{pattern_slug}.py"
    dest = REPO_ROOT / "leetcode" / TOPIC_DIRS[args.topic] / filename

    if dest.exists() and not args.force:
        print(f"Already exists: {dest.relative_to(REPO_ROOT).as_posix()} (use --force)")
        return 1

    dest.write_text(build(question, args.topic, args.pattern, slug), encoding="utf-8")
    print(f"Created {dest.relative_to(REPO_ROOT).as_posix()}")
    print(f"Next: fill in the approach, paste your solution, complete CASES, then")
    print(f"      python {dest.relative_to(REPO_ROOT).as_posix()}")
    print(f"      python tools/build_tracker.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
