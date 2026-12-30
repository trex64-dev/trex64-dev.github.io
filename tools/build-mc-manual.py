"""Render the existing MultiCore release manual. Optional argument: local docs/manual directory."""

import html, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
import markdown
import nh3

root = Path(__file__).resolve().parents[1] / "dist/mc"
folder = root / "manual"
catalog = json.loads((root / "data/catalog.json").read_text())
tag = catalog["release"]
if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", tag):
    raise ValueError("Invalid host tag")
with tempfile.TemporaryDirectory() as work:
    if len(sys.argv) > 1:
        source_dir = Path(sys.argv[1])
    else:
        subprocess.run(
            [
                "git",
                "clone",
                "--quiet",
                "--depth=1",
                "--filter=blob:none",
                "--sparse",
                "--branch",
                tag,
                "https://github.com/Jondalar/TRX64U-MultiCore.git",
                work,
            ],
            check=True,
        )
        subprocess.run(
            ["git", "sparse-checkout", "set", "docs/manual"], cwd=work, check=True
        )
        source_dir = Path(work) / "docs/manual"
    docs = {
        p.stem: p.read_text()
        for p in sorted(source_dir.glob("[0-9][0-9]-*.md"))
        if not p.name.startswith("00")
    }
    if "04-boot-menu" not in docs:
        raise ValueError("Missing host manual")
    if folder.exists():
        shutil.rmtree(folder)
    (folder / "img").mkdir(parents=True)
    for image in (source_dir / "img").glob("*.png"):
        if not image.is_symlink():
            shutil.copyfile(image, folder / "img" / image.name)
shutil.copyfile(root.parent / "assets/multicore-boot-menu.png", folder / "img/boot-current.png")
# Only show edited instructions for the release they were checked against.
guide = root.parents[1] / "content" / "multicore.md"
references = {}
if tag == "v0.4.0":
    # Pictures of the released host, taken after the tag: they replace the ones of the release with the same name.
    for image in (root.parents[1] / "content" / "img").glob("*.png"):
        shutil.copyfile(image, folder / "img" / image.name)
    chapters = re.split(r"(?m)(?=^# )", guide.read_text().strip())[1:]
    if len(chapters) != len(docs):
        raise ValueError("Guide and release chapter counts differ")
    references = {"ref-" + key: text for key, text in docs.items()}
    docs = dict(zip(docs, chapters))

host = catalog["host"]["t50"]
docs["installer"] = (root / host["INSTALL.md"]["file"]).read_text()
docs["release"] = (root / "data/release.md").read_text()
if not docs["release"].startswith("# "):
    docs["release"] = "# Release notes " + tag + "\n\n" + docs["release"]
header = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>TRX64 MultiCore</title><link rel="stylesheet" href="../style.css">
<link rel="stylesheet" href="../reader.css"><script defer src="../reader.js"></script></head>
<body><div class="wrap reader"><header class="mast"><a class="identity" href="../"><b>TRX64</b><i>/</i> MultiCore</a>
<nav class="links"><a href="../install.html">Install</a><a href="../download.html">Download</a></nav></header>"""
footer = """<footer class="foot"><a href="release.html">Release notes</a><a href="./">User manual</a><a href="../support.html">Support</a>
<a href="../../legal.html">Legal notice</a></footer></div></body></html>"""
titles = {key: value.splitlines()[0].lstrip("# ") for key, value in docs.items()}
titles.update(installer="Release installation guide", release="Release notes")
search = []


def page(key, title, body, toc=""):
    chapters = ""
    for k, name in titles.items():
        active = ' aria-current="page"' if k == key.removeprefix("ref-") else ""
        chapters += f'<a href="{k}.html"{active}>{html.escape(name)}</a>'
    layout = f"""
 <div class="bar"><a href="./">User manual · {catalog['release']}</a>
 <button id="find">Search manual <kbd>/</kbd></button></div>
 <div class="layout">
 <details class="rail" open><summary>Chapters</summary><nav aria-label="Chapters">{chapters}</nav></details>
 {toc}
 <main class="book">{body}</main></div>
 <dialog id="searchBox" aria-label="Search manual">
 <form method="dialog"><input type="search" placeholder="Search the entire manual" aria-label="Search the entire manual"><button aria-label="Close search">✕</button></form>
 <p role="status"></p><div id="results"></div></dialog>
 <dialog id="zoom" aria-label="Screenshot"><button aria-label="Close image">✕</button><img alt=""></dialog>
 """
    (folder / (key + ".html")).write_text(
        header.replace("<title>", "<title>" + html.escape(title) + " · ")
        + layout
        + footer
    )


rows = ""
for i, (key, source) in enumerate({**docs, **references}.items()):
    short_key = key.removeprefix("ref-")
    title = titles[short_key]
    is_reference = key in references
    if is_reference:
        title = "Reference · " + title
    source = re.sub(
        r"\]\(([\w-]+)\.md(#[\w-]+)?\)",
        lambda m: "](" + ("index" if m[1] == "00-index" else m[1]) + ".html" + (m[2] or "") + ")",
        source,
    )
    source = source.replace(
        "https://github.com/Jondalar/TRX64U-MultiCore/releases/latest/download/hostrecovery.bin",
        "../" + host["hostrecovery.bin"]["file"],
    )
    source = re.sub(r"\[([^\]]+)\]\(https://github.com/[^)]+\)", r"\1", source)
    md = markdown.Markdown(extensions=["tables", "fenced_code", "toc", "sane_lists"])
    body = nh3.clean(
        md.convert(source),
        attributes={"h" + str(n): {"id"} for n in range(1, 7)}
        | {"img": {"src", "alt", "title"}, "a": {"href", "title"}},
        link_rel=None,
    )
    body = body.replace("<table>", '<div class="scroll"><table>').replace(
        "</table>", "</table></div>"
    )
    body = re.sub(
        r'<img ([^>]*?)src="(img/[^"]+)"([^>]*?)>',
        r'<a href="\2"><img loading="lazy" \1src="\2"\3></a>',
        body,
    )
    body = re.sub(
        r'<p>(<a href="img/.*?</a>)</p>\s*<p><em>(.*?)</em></p>',
        r"<figure>\1<figcaption>\2</figcaption></figure>",
        body,
    )
    links = [
        f'<a href="{k}.html">{html.escape(titles[k])}</a>'
        for k in list(docs)[max(i - 1, 0) : i + 2]
        if k != key
    ]
    body = re.sub(
        r"<strong>(F[1-8]|[A-Z]|RETURN|ENTER|ESC|SHIFT|C=|UP|DOWN|LEFT|RIGHT|SPACE|DEL|HOME|CTRL|RUN/STOP|&lt;-|[+-])</strong>",
        r"<kbd>\1</kbd>",
        body,
    )
    body = re.sub(
        r"<blockquote>\s*<p><strong>(WARNING|CAUTION)",
        r'<blockquote class="\1"><p><strong>\1',
        body,
    )

    if is_reference:
        body = (
            f'<a class="back-guide" href="{short_key}.html">← {html.escape(titles[short_key])}</a>'
            + body
        )
    elif "ref-" + key in references:
        body = (
            '<div class="simple-guide">'
            + body
            + f'<a class="back-guide" href="ref-{key}.html">Full chapter reference →</a></div>'
        )

    def plain(text):
        return " ".join(html.unescape(re.sub("<[^>]+>", " ", text)).split())

    for section in re.split(r"(?=<h[1-6] )", body):
        h = re.match(r'<h[1-6] id="([^"]+)">(.*?)</h[1-6]>', section)
        if h:
            search.append(
                [
                    key + ".html#" + h[1],
                    title,
                    plain(h[2]),
                    plain(section[h.end() :]),
                ]
            )
    toc = (
        '<details open class="rail sections"><summary>On this page</summary>'
        + md.toc
        + "</details>"
        if "<h2" in body
        else ""
    )
    page(
        key,
        title,
        body + '<nav class="turn">' + " · ".join(links) + "</nav>",
        toc,
    )
    if is_reference:
        continue
    rows += f'<li><a href="{key}.html">{html.escape(titles[key])} →</a></li>'
page(
    "index",
    "User manual",
    '<h1>User manual</h1><nav class="quick"><a href="02-installation.html">First install →</a><a href="09-update-restore-package.html">Update →</a><a href="15-troubleshooting.html">Troubleshooting →</a></nav><ul class="chapters">'
    + rows
    + "</ul>",
)
(folder / "search.json").write_text(json.dumps(search, ensure_ascii=False))
