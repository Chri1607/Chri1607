#!/usr/bin/env python3
"""Render README.md into preview/index.html for local visual testing.

    python scripts/preview.py            # local renderer (offline, approximate GFM)
    python scripts/preview.py --github   # GitHub's own renderer + sanitizer (public Markdown API)

Then serve the repository root and open the preview:

    python -m http.server 8000
    http://localhost:8000/preview/

Preview-only features (not available on GitHub): the theme and width toggles. GitHub
selects <picture> sources from the viewer's colour-scheme preference and never runs JS.
"""
from __future__ import annotations

import html
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "preview" / "index.html"


def inline(s: str) -> str:
    s = re.sub(r"`([^`]+)`", lambda m: f"<code>{html.escape(m.group(1))}</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*(?!\*)(.+?)\*", r"<em>\1</em>", s)
    s = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img src="\2" alt="\1">', s)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)


def render_local(md: str) -> str:
    """Approximate GFM for the constructs this README uses."""
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    out = []
    for block in re.split(r"\n\s*\n", md.strip()):
        lines = block.strip().splitlines()
        first = lines[0]
        if re.match(r"<(picture|p|div|table|details)\b", first):
            out.append(block)
        elif first.startswith("#"):
            level = len(first) - len(first.lstrip("#"))
            out.append(f"<h{level}>{inline(first[level:].strip())}</h{level}>")
        elif first.startswith("|"):
            rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in lines]
            head = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
            body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[2:])
            out.append(f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>")
        elif first.startswith(">"):
            quote = " ".join(ln.lstrip("> ").strip() for ln in lines)
            out.append(f"<blockquote><p>{inline(quote)}</p></blockquote>")
        elif first.startswith("- "):
            out.append("<ul>" + "".join(f"<li>{inline(ln[2:])}</li>" for ln in lines) + "</ul>")
        else:
            out.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n".join(out)


def render_github(md: str) -> str:
    """POST to GitHub's public Markdown API (anonymous; rate limit 60 requests/hour)."""
    payload = json.dumps({"text": md, "mode": "gfm", "context": "Chri1607/Chri1607"}).encode()
    req = urllib.request.Request("https://api.github.com/markdown", data=payload, method="POST",
                                 headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-preview"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            rendered = resp.read().decode("utf-8")
    except urllib.error.URLError:  # e.g. Python builds without a CA bundle; curl uses the OS store
        rendered = subprocess.run(
            ["curl", "-sSf", "-X", "POST", "-H", "Accept: application/vnd.github+json",
             "--data-binary", "@-", "https://api.github.com/markdown"],
            input=payload, capture_output=True, check=True).stdout.decode("utf-8")
    # GitHub rewrites relative image URLs to the remote repository; point them back at local files.
    return re.sub(r'https://github\.com/Chri1607/Chri1607/(?:raw|blob)/[^/]+/', "../", rendered)


PAGE = """<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Profile preview · Chri1607</title>
<style>
:root{--bg:#0d1117;--fg:#e6edf3;--muted:#9198a1;--border:#3d444d;--link:#4493f8;--code:#151b23}
[data-theme=light]{--bg:#fff;--fg:#1f2328;--muted:#59636e;--border:#d1d9e0;--link:#0969da;--code:#f6f8fa}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif}
.bar{position:sticky;top:0;z-index:1;display:flex;gap:8px;align-items:center;flex-wrap:wrap;padding:8px 16px;
  background:var(--code);border-bottom:1px solid var(--border);font-size:12px;color:var(--muted)}
.bar button{font:inherit;color:var(--fg);background:transparent;border:1px solid var(--border);border-radius:6px;padding:3px 9px;cursor:pointer}
.bar button[aria-pressed=true]{border-color:var(--link);color:var(--link)}
.bar span{margin-left:auto}
.wrap{max-width:var(--w,896px);margin:24px auto;padding:0 16px}
.card{border:1px solid var(--border);border-radius:6px}
.card-head{padding:10px 16px;border-bottom:1px solid var(--border);font-size:14px;color:var(--muted)}
.markdown-body{padding:var(--pad,24px)}
.markdown-body img{max-width:100%;vertical-align:middle}
.markdown-body picture{display:block;margin:0 0 16px}
.markdown-body picture img{display:block}
.markdown-body h3{font-size:1.25em;font-weight:600;margin:24px 0 16px;line-height:1.25}
.markdown-body p,.markdown-body ul,.markdown-body table{margin:0 0 16px}
.markdown-body ul{padding-left:2em}
.markdown-body table{border-collapse:collapse;display:block;width:max-content;max-width:100%;overflow:auto}
.markdown-body th,.markdown-body td{border:1px solid var(--border);padding:6px 13px}
.markdown-body th{font-weight:600}
.markdown-body blockquote{margin:0 0 16px;padding:0 1em;color:var(--muted);border-left:.25em solid var(--border)}
.markdown-body blockquote p{margin:0}
.markdown-body sub{font-size:75%;line-height:0;vertical-align:baseline;position:relative;bottom:-.25em}
.markdown-body a{color:var(--link);text-decoration:none}
.markdown-body code{background:var(--code);padding:.2em .4em;border-radius:6px;font-size:85%}
.markdown-body .anchor,.markdown-body .octicon{display:none}
</style>
</head>
<body>
<div class="bar" role="toolbar" aria-label="Preview controls (preview only)">
  <strong>PREVIEW</strong>
  <button data-theme-set="dark">Dark</button><button data-theme-set="light">Light</button>
  <button data-width="896px">Desktop</button><button data-width="390px">Mobile 390</button>
  <span>__SOURCE__ · toggles are preview-only; GitHub follows the viewer's OS/browser theme</span>
</div>
<div class="wrap"><div class="card"><div class="card-head">Chri1607 / README.md</div><article class="markdown-body">
__BODY__
</article></div></div>
<script>
const root=document.documentElement;
let mode={theme:'dark',mobile:false};
// Mirror <picture> source selection: each media query is "all" or "not all" for the chosen theme and width.
function sources(){document.querySelectorAll('picture source').forEach(s=>{
  const m=s.dataset.media||s.media; s.dataset.media=m;
  const ok=m.split(/\\s+and\\s+/).every(p=>p.includes('prefers-color-scheme')?p.includes(mode.theme):
    p.includes('max-width')?mode.mobile:true);
  s.media=ok?'all':'not all';});}
function theme(t){root.dataset.theme=mode.theme=t;sources();
  document.querySelectorAll('[data-theme-set]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.themeSet===t));}
function width(w){const wrap=document.querySelector('.wrap');wrap.style.setProperty('--w',w);
  mode.mobile=parseInt(w)<600;wrap.style.setProperty('--pad',mode.mobile?'16px':'24px');sources();
  document.querySelectorAll('[data-width]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.width===w));}
document.querySelectorAll('[data-theme-set]').forEach(b=>b.onclick=()=>theme(b.dataset.themeSet));
document.querySelectorAll('[data-width]').forEach(b=>b.onclick=()=>width(b.dataset.width));
const q=new URLSearchParams(location.search);
theme(q.get('theme')||(matchMedia('(prefers-color-scheme: light)').matches?'light':'dark'));
width(q.get('width')||'896px');
</script>
</body>
</html>
"""


def main() -> None:
    md = (ROOT / "README.md").read_text(encoding="utf-8")
    use_github = "--github" in sys.argv
    body = render_github(md) if use_github else render_local(md)
    body = re.sub(r'(src|srcset|href)="(?!https?:|#|mailto:|\.\./)([^"]+)"', r'\1="../\2"', body)
    OUT.parent.mkdir(exist_ok=True)
    source = "GitHub renderer" if use_github else "local renderer"
    OUT.write_text(PAGE.replace("__BODY__", body).replace("__SOURCE__", source), encoding="utf-8", newline="\n")
    print(f"wrote {OUT.relative_to(ROOT)} ({source})")


if __name__ == "__main__":
    main()
