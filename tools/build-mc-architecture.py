"""Render content/mc-architecture.md to dist/mc/architecture/index.html. The result is committed; run this after a change of the text or a diagram.
A line {{name|caption}} places the diagram of that name from tools/mc_architecture/dias.py."""

import html, re, sys
from pathlib import Path

base = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(base / "tools/mc_architecture"))
from dias import A

source = (base / "content/mc-architecture.md").read_text()


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)


def table(lines):
    rows = [[c.strip() for c in l.strip("|").split("|")] for l in lines]
    head = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
    body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[2:])
    return f'<div class="scroll" tabindex="0"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def anchor(heading):
    return "s" + heading.split()[0].rstrip(".").replace(".", "-") if heading[0].isdigit() else heading.lower()


def render(text):
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.split("\n")
        if block.startswith("{{"):
            name, caption = block[2:-2].split("|", 1)
            out.append(f'<figure class="diagram"><div tabindex="0" role="region" aria-label="Diagram, scrolls sideways">{A[name].html()}</div>'
                       f"<figcaption>{inline(caption)}</figcaption></figure>")
        elif block.startswith("### "):
            out.append(f'<h3 id="{anchor(block[4:])}">{inline(block[4:])}</h3>')
        elif block.startswith("|"):
            out.append(table(lines))
        elif block.startswith("- "):
            out.append("<ul>" + "".join(f"<li>{inline(l[2:])}</li>" for l in lines) + "</ul>")
        elif block.startswith("1. "):
            out.append("<ol>" + "".join(f"<li>{inline(re.sub('^[0-9]+. ', '', l))}</li>" for l in lines) + "</ol>")
        else:
            out.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n".join(out)


head, *chapters = re.split(r"\n## ", source)
title, lead = head[2:].split("\n", 1)
toc, body = "", ""
for chapter in chapters:
    h, text = chapter.split("\n", 1)
    subs = "".join(f'<li><a href="#{anchor(x)}">{html.escape(x)}</a></li>' for x in re.findall(r"^### (.*)", text, re.M)) if h[:2] in ("6.", "7.") else ""
    toc += f'<li><a href="#{anchor(h)}">{html.escape(h)}</a>{"<ul>" + subs + "</ul>" if subs else ""}</li>'
    body += f'<h2 id="{anchor(h)}">{html.escape(h)}</h2>\n{render(text)}\n'

(base / "dist/mc/architecture").mkdir(exist_ok=True)
(base / "dist/mc/architecture/index.html").write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Architecture of TRX64 MultiCore: host, cores, deployment, flash, start-up, installation, FPGA types and network, with diagrams.">
<title>Architecture · TRX64 MultiCore</title><link rel="stylesheet" href="../style.css">
<link rel="stylesheet" href="../reader.css"><link rel="stylesheet" href="../architecture.css"></head>
<body><div class="wrap reader architecture"><header class="mast"><a class="identity" href="../"><b>TRX64</b><i>/</i> MultiCore</a>
<nav class="links"><a href="../manual/">Manual</a><a href="../contribute.html">Contribute</a><a href="../../">trx64.org ↗</a></nav></header>
<div class="layout"><details open class="rail sections"><summary>Chapters</summary><ul>{toc}</ul></details>
<main class="book"><h1>{html.escape(title)}</h1><p>{inline(lead.strip())}</p>
{body}</main></div>
<footer class="foot"><a href="../manual/release.html">Release notes</a><a href="../manual/">User manual</a><a href="../support.html">Support</a><a href="../../legal.html">Legal notice</a></footer></div>
<script>
const rail = document.querySelector('.rail'), narrow = matchMedia('(max-width: 1000px)');
const fit = () => rail.open = !narrow.matches;
fit(); narrow.addEventListener('change', fit);
rail.addEventListener('click', e => {{ if (narrow.matches && e.target.closest('a')) rail.open = false; }});
const links = [...rail.querySelectorAll('a')], heads = links.map(a => document.getElementById(a.hash.slice(1)));
let active;
function track() {{
  const next = links[heads.findLastIndex(h => h.getBoundingClientRect().top <= 90)];
  if (next === active) return;
  active?.removeAttribute('aria-current'); active = next; active?.setAttribute('aria-current', 'location');
}}
addEventListener('scroll', track, {{passive: true}}); track();
</script></body></html>
""")
