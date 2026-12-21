"""Build slides/final_project.pdf from slides/final_project.md.

Run from the project folder:  uv run --with markdown slides/build_slides.py
Needs Microsoft Edge (used in headless mode to print the HTML to PDF).
Slides in the .md file are separated by a line that contains only ---
"""
import os
import re
import subprocess

import markdown

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "final_project.md")
HTML_FILE = os.path.join(HERE, "_slides.html")
PDF_FILE = os.path.join(HERE, "final_project.pdf")
EDGE_PATHS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]

CSS = """
@page { size: 1280px 720px; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font-family: "Microsoft JhengHei", Arial, sans-serif; color: #000; font-size: 20px; }
section { width: 1280px; height: 720px; padding: 34px 56px; page-break-after: always; overflow: hidden; position: relative; }
section:last-child { page-break-after: auto; }
h1 { font-size: 34px; margin: 0 0 16px 0; border-bottom: 2px solid #000; padding-bottom: 8px; }
section:first-child h1 { font-size: 52px; border: none; margin-top: 90px; }
table { border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 17px; }
th, td { border: 1px solid #000; padding: 5px 9px; text-align: left; vertical-align: top; }
th { background: #eee; }
code { font-family: Consolas, "Courier New", monospace; font-size: 0.88em; }
img { display: block; margin: 8px auto; max-width: 100%; max-height: 470px; }
section table ~ p img { max-height: 245px; }
section h1 + p:last-child img { max-height: 565px; }   /* a slide with only one big figure (exploded view) */
section h1 + p:nth-last-child(2) img { max-height: 500px; }   /* figure followed by one caption line */
blockquote { margin: 10px 0; padding: 4px 18px; border-left: 4px solid #000; }
ul { margin: 8px 0; padding-left: 26px; }
li { margin: 4px 0; }
p { margin: 8px 0; }
"""


def find_edge():
    """Return the path of msedge.exe, or None if Edge is not installed."""
    for path in EDGE_PATHS:
        if os.path.exists(path):
            return path
    return None


def build_html():
    """Read the markdown file and write a simple HTML file (one <section> per slide)."""
    with open(SOURCE, encoding="utf-8") as file:
        text = file.read()
    parts = [p.strip() for p in re.split(r"^---\s*$", text, flags=re.MULTILINE) if p.strip()]
    sections = []
    for part in parts:
        body = markdown.markdown(part, extensions=["tables"])
        sections.append("<section>" + body + "</section>")
    html = ("<!DOCTYPE html><html><head><meta charset='utf-8'><style>" + CSS + "</style></head><body>"
            + "\n".join(sections) + "</body></html>")
    with open(HTML_FILE, "w", encoding="utf-8") as file:
        file.write(html)
    return len(parts)


def main():
    """Make the HTML, print it to PDF with Edge."""
    count = build_html()
    edge = find_edge()
    if edge is None:
        print("Edge not found. Open", HTML_FILE, "in a browser and print to PDF (size 1280x720).")
        return
    if os.path.exists(PDF_FILE):
        os.remove(PDF_FILE)
    profile = os.path.join(HERE, "_edge_profile")
    subprocess.run([edge, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    "--user-data-dir=" + profile, "--print-to-pdf=" + PDF_FILE,
                    "file:///" + HTML_FILE.replace("\\", "/")], timeout=120, check=False)
    print("slides:", count, "| pdf exists:", os.path.exists(PDF_FILE))


if __name__ == "__main__":
    main()
