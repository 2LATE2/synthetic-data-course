"""Render REPORT.md to REPORT.pdf (A4) with a headless Chromium browser.

    uv run --no-project --with markdown python scripts/report_pdf.py [browser.exe]

Needs the `markdown` package and Microsoft Edge or Google Chrome. The default
browser path is Edge's on Windows.
"""

import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
CSS = """
@page { size: A4; margin: 15mm 14mm; }
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 10pt;
       line-height: 1.35; color: #111; }
h1 { font-size: 16pt; margin: 0 0 2pt 0; }
h2 { font-size: 12.5pt; margin: 11pt 0 4pt 0; border-bottom: 1px solid #bbb; }
p { margin: 4pt 0; }
table { border-collapse: collapse; width: 100%; margin: 5pt 0; font-size: 8.6pt; }
th, td { border: 1px solid #ccc; padding: 2pt 4pt; vertical-align: top; }
th { background: #f0f0f0; }
img { display: block; max-width: 100%; margin: 5pt auto; }
code { font-size: 9pt; }
"""


def main():
    browser = sys.argv[1] if len(sys.argv) > 1 else EDGE
    body = markdown.markdown(
        (ROOT / "REPORT.md").read_text(encoding="utf-8"), extensions=["tables"]
    )
    html = (
        "<!doctype html><html><head><meta charset='utf-8'>"
        f"<base href='{ROOT.as_uri()}/'><style>{CSS}</style></head>"
        f"<body>{body}</body></html>"
    )
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "report.html"
        page.write_text(html, encoding="utf-8")
        subprocess.run(
            [
                browser,
                "--headless",
                "--disable-gpu",
                "--no-pdf-header-footer",
                f"--print-to-pdf={ROOT / 'REPORT.pdf'}",
                page.as_uri(),
            ],
            check=True,
            capture_output=True,
        )
    print(f"written {ROOT / 'REPORT.pdf'}")


if __name__ == "__main__":
    main()
