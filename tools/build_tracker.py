"""Build docs/index.html -- the GitHub Pages tracker -- from the solution files.

Every solution file carries a module-level META dict. This script walks the
repo, reads each META with ast.literal_eval (it never imports or executes a
solution), and renders one HTML table plus a per-topic progress summary.

    python tools/build_tracker.py

Each row links out to the LeetCode problem and in to the code in this repo, so
the page is both a tracker and an index of your own solutions.
"""

from __future__ import annotations

import ast
import datetime as dt
import html
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Where the "Code" column points. Override with INTERVIEW_PREP_REPO_URL, or set
# it to "" to fall back to paths relative to docs/.
REPO_URL = os.environ.get(
    "INTERVIEW_PREP_REPO_URL", "https://github.com/zemingzhang1/interview-prep"
)
BRANCH = "main"

# Topic order matches the tracker spreadsheet.
TOPIC_ORDER = [
    "Arrays and hashing",
    "Two pointers and sliding window",
    "Stack",
    "Binary search",
    "Linked list",
    "Trees and BST",
    "Tries",
    "Heaps",
    "Backtracking",
    "Graphs",
    "Topological sort",
    "Advanced graphs",
    "Dynamic programming 1D",
    "Dynamic programming 2D",
    "Greedy",
    "Intervals",
    "Math, bits, matrix and design",
]

STATUS_CLASS = {
    "Done": "done",
    "In progress": "wip",
    "Redo": "redo",
    "Not started": "todo",
}


def read_meta(path: Path) -> dict | None:
    """Pull the META dict out of a solution file without executing it."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (SyntaxError, UnicodeDecodeError) as exc:
        print(f"  skip {path.name}: {exc}")
        return None

    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        names = [t.id for t in node.targets if isinstance(t, ast.Name)]
        if "META" not in names:
            continue
        try:
            meta = ast.literal_eval(node.value)
        except ValueError as exc:
            print(f"  skip {path.name}: META is not a literal ({exc})")
            return None
        if isinstance(meta, dict):
            meta["_path"] = path.relative_to(REPO_ROOT).as_posix()
            return meta
    return None


def collect() -> list[dict]:
    metas = []
    for folder in ("leetcode", "non-leetcode"):
        root = REPO_ROOT / folder
        if not root.is_dir():
            continue
        for path in sorted(root.rglob("*.py")):
            if path.name.startswith("_"):
                continue
            meta = read_meta(path)
            if meta:
                metas.append(meta)
    return metas


# Set by --standalone: render the code column as plain text instead of links,
# for a build served somewhere that has no repo next to it.
STANDALONE = False


def code_link(rel_path: str) -> str:
    if REPO_URL:
        return f"{REPO_URL.rstrip('/')}/blob/{BRANCH}/{rel_path}"
    # Served from docs/, so climb one level back into the repo.
    return f"../{rel_path}"


def code_cell(rel_path: str) -> str:
    if STANDALONE:
        return f"<span class=code title='{e(rel_path)}'>{e(rel_path.split('/')[-1])}</span>"
    return f"<a class=code href='{e(code_link(rel_path))}'>code</a>"


def sort_key(meta: dict):
    topic = meta.get("topic", "")
    rank = TOPIC_ORDER.index(topic) if topic in TOPIC_ORDER else len(TOPIC_ORDER)
    return (rank, meta.get("id") or 0, meta.get("title", ""))


def e(value) -> str:
    return html.escape(str(value or ""))


def render(metas: list[dict]) -> str:
    metas = sorted(metas, key=sort_key)

    rows = []
    for i, m in enumerate(metas, start=1):
        status = m.get("status", "Not started")
        url = m.get("url", "")
        title = e(m.get("title", m["_path"]))
        problem_cell = f'<a href="{e(url)}" target="_blank" rel="noopener">{title}</a>' if url else title
        rows.append(
            "<tr>"
            f"<td class=num>{i}</td>"
            f"<td>{e(m.get('topic'))}</td>"
            f"<td>{problem_cell}</td>"
            f"<td class='diff {e(m.get('difficulty','')).lower()}'>{e(m.get('difficulty'))}</td>"
            f"<td>{e(m.get('pattern'))}</td>"
            f"<td><span class='pill {STATUS_CLASS.get(status, 'todo')}'>{e(status)}</span></td>"
            f"<td class=num>{e(m.get('date_done'))}</td>"
            f"<td class=cx>{e(m.get('time_complexity'))}</td>"
            f"<td>{code_cell(m['_path'])}</td>"
            f"<td class=notes>{e(m.get('notes'))}</td>"
            "</tr>"
        )

    by_topic: dict[str, dict[str, int]] = {}
    for m in metas:
        bucket = by_topic.setdefault(m.get("topic", "Uncategorized"), {"n": 0, "done": 0, "redo": 0})
        bucket["n"] += 1
        if m.get("status") == "Done":
            bucket["done"] += 1
        elif m.get("status") == "Redo":
            bucket["redo"] += 1

    summary = []
    for topic in TOPIC_ORDER + [t for t in by_topic if t not in TOPIC_ORDER]:
        b = by_topic.get(topic)
        if not b:
            continue
        pct = round(100 * b["done"] / b["n"]) if b["n"] else 0
        summary.append(
            "<tr>"
            f"<td>{e(topic)}</td><td class=num>{b['n']}</td><td class=num>{b['done']}</td>"
            f"<td class=num>{b['redo']}</td>"
            f"<td class=bar><div class=track><div class=fill style='width:{pct}%'></div></div>"
            f"<span class=pct>{pct}%</span></td>"
            "</tr>"
        )

    total = len(metas)
    total_done = sum(1 for m in metas if m.get("status") == "Done")
    built = dt.date.today().isoformat()

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Interview Prep Tracker</title>
<style>
  :root {{
    --bg: #ffffff; --fg: #1a1a1a; --muted: #6b7280; --line: #e5e7eb;
    --card: #f9fafb; --accent: #2563eb;
    --easy: #15803d; --medium: #b45309; --hard: #b91c1c;
    --done: #dcfce7; --done-fg: #15803d; --wip: #dbeafe; --wip-fg: #1d4ed8;
    --redo: #fee2e2; --redo-fg: #b91c1c; --todo: #f3f4f6; --todo-fg: #6b7280;
  }}
  @media (prefers-color-scheme: dark) {{
    :root:not([data-theme="light"]) {{
      --bg: #0f1115; --fg: #e6e6e6; --muted: #9ca3af; --line: #272b33;
      --card: #16181d; --accent: #60a5fa;
      --easy: #4ade80; --medium: #fbbf24; --hard: #f87171;
      --done: #14301f; --done-fg: #4ade80; --wip: #15243d; --wip-fg: #60a5fa;
      --redo: #3b1618; --redo-fg: #f87171; --todo: #1e2127; --todo-fg: #9ca3af;
    }}
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 32px 16px 64px; background: var(--bg); color: var(--fg);
    font: 15px/1.5 ui-sans-serif, -apple-system, "Segoe UI", Roboto, sans-serif;
  }}
  .wrap {{ max-width: 1200px; margin: 0 auto; }}
  h1 {{ font-size: 24px; margin: 0 0 4px; letter-spacing: -0.01em; }}
  h2 {{ font-size: 15px; text-transform: uppercase; letter-spacing: 0.06em;
       color: var(--muted); margin: 40px 0 12px; font-weight: 600; }}
  .sub {{ color: var(--muted); font-size: 13px; margin: 0 0 8px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13.5px; }}
  th, td {{ text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--line);
           vertical-align: top; }}
  th {{ font-size: 11.5px; text-transform: uppercase; letter-spacing: 0.05em;
       color: var(--muted); font-weight: 600; white-space: nowrap; }}
  tbody tr:hover {{ background: var(--card); }}
  td.num, td.cx {{ font-variant-numeric: tabular-nums; white-space: nowrap;
                  font-family: ui-monospace, "Cascadia Code", Consolas, monospace;
                  font-size: 12.5px; color: var(--muted); }}
  td.notes {{ color: var(--muted); max-width: 360px; }}
  a {{ color: var(--accent); text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}
  a.code {{ font-family: ui-monospace, Consolas, monospace; font-size: 12px; }}
  .diff.easy {{ color: var(--easy); }} .diff.medium {{ color: var(--medium); }}
  .diff.hard {{ color: var(--hard); }}
  .diff {{ font-weight: 600; font-size: 12.5px; }}
  .pill {{ display: inline-block; padding: 2px 9px; border-radius: 999px;
          font-size: 11.5px; font-weight: 600; white-space: nowrap; }}
  .pill.done {{ background: var(--done); color: var(--done-fg); }}
  .pill.wip {{ background: var(--wip); color: var(--wip-fg); }}
  .pill.redo {{ background: var(--redo); color: var(--redo-fg); }}
  .pill.todo {{ background: var(--todo); color: var(--todo-fg); }}
  .track {{ display: inline-block; width: 140px; height: 6px; border-radius: 999px;
           background: var(--line); overflow: hidden; vertical-align: middle; }}
  .fill {{ height: 100%; background: var(--accent); }}
  .pct {{ margin-left: 8px; font-size: 12px; color: var(--muted);
         font-variant-numeric: tabular-nums; }}
  .cards {{ display: flex; gap: 12px; flex-wrap: wrap; margin: 20px 0 0; }}
  .card {{ background: var(--card); border: 1px solid var(--line); border-radius: 10px;
          padding: 12px 16px; min-width: 110px; }}
  .card .k {{ font-size: 11.5px; text-transform: uppercase; letter-spacing: 0.05em;
             color: var(--muted); }}
  .card .v {{ font-size: 22px; font-weight: 650; font-variant-numeric: tabular-nums; }}
  footer {{ margin-top: 48px; color: var(--muted); font-size: 12px; }}
  @media (max-width: 760px) {{
    td.notes, th.notes, td.cx, th.cx {{ display: none; }}
    body {{ padding-left: 16px; padding-right: 16px; }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Interview prep tracker</h1>
  <p class="sub">{
    "Snapshot of the interview-prep repo. Each problem links to LeetCode; the "
    "last column names the file holding the solution, its test cases and the "
    "full problem statement."
    if STANDALONE else
    "Generated from the solution files in this repo. Click a problem for "
    "LeetCode, or <strong>code</strong> for the solution, its test cases and "
    "the full problem statement."
  }</p>

  <div class="cards">
    <div class="card"><div class="k">Written up</div><div class="v">{total}</div></div>
    <div class="card"><div class="k">Done</div><div class="v">{total_done}</div></div>
    <div class="card"><div class="k">Topics</div><div class="v">{len(by_topic)}</div></div>
  </div>

  <h2>Problems</h2>
  <table>
    <thead><tr>
      <th>#</th><th>Topic</th><th>Problem</th><th>Difficulty</th>
      <th>Data structure / algorithm</th><th>Status</th><th>Date done</th>
      <th class="cx">Time</th><th>Code</th><th class="notes">Notes</th>
    </tr></thead>
    <tbody>
      {chr(10).join("      " + r for r in rows) if rows else '<tr><td colspan="10">Nothing yet.</td></tr>'}
    </tbody>
  </table>

  <h2>Progress by topic</h2>
  <table>
    <thead><tr>
      <th>Topic</th><th>Written up</th><th>Done</th><th>Redo</th><th>Progress</th>
    </tr></thead>
    <tbody>
      {chr(10).join("      " + r for r in summary) if summary else '<tr><td colspan="5">Nothing yet.</td></tr>'}
    </tbody>
  </table>

  <footer>Built {built} by tools/build_tracker.py &middot; counts cover the
  problems written up in this repo, not the full study list.</footer>
</div>
</body>
</html>
"""


def main() -> int:
    global STANDALONE

    argv = sys.argv[1:]
    STANDALONE = "--standalone" in argv
    argv = [a for a in argv if a != "--standalone"]

    metas = collect()
    out = Path(argv[0]).resolve() if argv else REPO_ROOT / "docs" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(metas), encoding="utf-8")
    try:
        shown = out.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        shown = str(out)
    print(f"Wrote {shown} with {len(metas)} problem(s).")
    if not REPO_URL and not STANDALONE:
        print("Tip: set INTERVIEW_PREP_REPO_URL (or REPO_URL in this file) once you")
        print("push, so the Code column links to GitHub rather than a relative path.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
