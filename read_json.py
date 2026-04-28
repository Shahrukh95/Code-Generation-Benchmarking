import json
import webbrowser
import os
from html import escape

DATA_FILE = "data/task_dataset.json"
OUTPUT_HTML = "problem_preview.html"

HTML_KEYS = {"description"}

with open(DATA_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

problems = data if isinstance(data, list) else [data]


def render_value(key, value):
    if key in HTML_KEYS and isinstance(value, str):
        return f'<div class="html-value">{value}</div>'
    if isinstance(value, str):
        return f"<pre>{escape(value)}</pre>"
    if isinstance(value, (dict, list)):
        return f"<pre>{escape(json.dumps(value, indent=2, ensure_ascii=False))}</pre>"
    return f'<span class="scalar">{escape(str(value))}</span>'


def render_problem(i, p):
    n = i + 1
    title = f"{n}. {p.get('task_name', f'Problem {i}')} (problem_idx={p.get('problem_idx', '?')})"
    rows = "".join(
        f'<tr><th>{escape(k)}</th><td>{render_value(k, v)}</td></tr>'
        for k, v in p.items()
    )
    return (
        f'<details id="p{i}"><summary>{escape(title)}</summary>'
        f'<table>{rows}</table></details>'
    )


toc = "\n".join(
    f'<li><a href="#p{i}">{i + 1}. {escape(str(p.get("task_name", "")))}</a></li>'
    for i, p in enumerate(problems)
)

sections = "\n".join(render_problem(i, p) for i, p in enumerate(problems))

html_page = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>Task Dataset ({len(problems)} problems)</title>
<style>
  body {{ font-family: -apple-system, Arial, sans-serif; max-width: 1100px; margin: 40px auto; line-height: 1.5; padding: 0 20px; }}
  h1 {{ margin-bottom: 10px; }}
  details {{ margin-top: 12px; border: 1px solid #ddd; border-radius: 6px; }}
  summary {{ background: #222; color: #fff; padding: 12px 16px; border-radius: 6px; cursor: pointer; font-size: 16px; font-weight: 600; list-style: none; }}
  summary::-webkit-details-marker {{ display: none; }}
  summary::before {{ content: "▶  "; display: inline-block; transition: transform 0.15s; }}
  details[open] > summary {{ border-radius: 6px 6px 0 0; }}
  details[open] > summary::before {{ content: "▼  "; }}
  details > table {{ margin: 0; }}
  nav {{ background: #f4f4f4; padding: 20px; border-radius: 8px; }}
  nav ol {{ columns: 2; margin: 0; }}
  table {{ border-collapse: collapse; width: 100%; margin-top: 10px; }}
  th, td {{ border: 1px solid #ddd; padding: 10px 14px; vertical-align: top; text-align: left; }}
  th {{ background: #fafafa; width: 200px; font-family: monospace; color: #444; }}
  pre {{ background: #f6f8fa; padding: 12px; border-radius: 5px; overflow-x: auto; margin: 0; font-size: 13px; white-space: pre-wrap; word-break: break-word; }}
  code {{ background: #f4f4f4; padding: 2px 4px; border-radius: 3px; }}
  .html-value pre {{ background: #f4f4f4; }}
  .scalar {{ font-family: monospace; }}
</style>
</head>
<body>
<h1>Task Dataset — {len(problems)} problems</h1>
<nav><ol>{toc}</ol></nav>
{sections}
</body>
</html>"""

with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
    f.write(html_page)

webbrowser.open("file://" + os.path.abspath(OUTPUT_HTML))
print(f"Opened {OUTPUT_HTML} in browser.")
