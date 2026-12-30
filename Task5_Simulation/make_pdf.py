"""Turn REPORT.md into Task5_Simulation_Report.pdf (needs markdown-it-py and Edge or Chrome)."""
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from markdown_it import MarkdownIt

HERE = Path(__file__).resolve().parent
CSS = """
@page { size: Letter; margin: 10mm 13mm; }
body { font: 9.6pt/1.33 Arial, sans-serif; color: #111; }
h1 { font-size: 17pt; margin: 0 0 4px; } h2 { font-size: 14pt; break-before: page; margin: 0 0 6px; }
p, ul, ol { margin: 5px 0; } li { margin: 1px 0; }
table { border-collapse: collapse; width: 100%; font-size: 7.8pt; line-height: 1.2; margin: 5px 0; }
td, th { border: 1px solid #bbb; padding: 0.8px 5px; text-align: left; overflow-wrap: anywhere; }
th { background: #eee; } td:first-child, th, .pass, .fail { white-space: nowrap; } tr { break-inside: avoid; }
.pass { color: #06662a; font-weight: bold; } .fail { color: #b00020; font-weight: bold; }
pre { font: 8pt/1.25 Consolas, monospace; background: #f4f4f4; padding: 5px 7px; margin: 5px 0; }
img { display: block; max-width: 100%; max-height: 74mm; margin: 4px auto; }
.inputs table { font-size: 7pt; } .inputs td, .inputs th { padding: 1px 3px; }
.inputs td:nth-child(5) { width: 34%; } .inputs td:nth-child(3), .inputs td:nth-child(4) { white-space: nowrap; }
"""


def browser():
    roots = [os.environ.get(k, "") for k in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA")]
    for r in roots:
        for p in ("Microsoft/Edge/Application/msedge.exe", "Google/Chrome/Application/chrome.exe"):
            if r and (Path(r) / p).exists():
                return str(Path(r) / p)
    found = shutil.which("chromium") or shutil.which("google-chrome")
    if not found:
        raise SystemExit("Edge or Chrome is needed to print the PDF")
    return found


html = MarkdownIt("commonmark").enable("table").render((HERE / "REPORT.md").read_text(encoding="utf-8"))
html = html.replace("<td>PASS</td>", '<td class="pass">PASS</td>').replace("<td>FAIL</td>", '<td class="fail">FAIL</td>')
html = html.replace('src="plots/', f'src="{HERE.as_uri()}/plots/')
html = re.sub(r"(<h2>Assumptions.*)", r'<div class="inputs">\1</div>', html, flags=re.S)
out = HERE / "Task5_Simulation_Report.pdf"
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
    page = Path(t) / "report.html"
    page.write_text(f"<!doctype html><html lang=en><meta charset=utf-8><title>Rover power design: seven simulations</title><style>{CSS}</style>{html}", encoding="utf-8")
    out.unlink(missing_ok=True)
    subprocess.run([browser(), "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={t}/profile",
                    f"--print-to-pdf={out}", page.as_uri()], check=True, timeout=90, capture_output=True)
print(out.name, out.stat().st_size, "bytes")
