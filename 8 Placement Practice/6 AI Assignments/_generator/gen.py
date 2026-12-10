"""Generate AI mini-project PDFs in the T.I.M.E. FSD assignment template.

Usage: python gen.py OUT_DIR [ID ...]
"""
import base64, html, re, subprocess, sys, tempfile
from pathlib import Path

import pymupdf

from projects import PROJECTS

HERE = Path(__file__).parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
LLM_API = "Groq API"          # change here if the trainers meant xAI's Grok
LLM_KEY = "GROQ_API_KEY"
LOGO = "data:image/png;base64," + base64.b64encode((HERE / "logo.png").read_bytes()).decode()

CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; color: #1e2430;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 595.28pt; height: 841.89pt; position: relative; overflow: hidden; page-break-after: always; }
.page:last-child { page-break-after: auto; }
.hdr { position: absolute; left: 42pt; right: 42pt; top: 16pt; height: 46pt; border-bottom: 1pt solid #294b8a; }
.hdr img { position: absolute; left: 0; top: 0; width: 40pt; height: 40pt; }
.hdr .org { position: absolute; left: 48pt; top: 4pt; }
.hdr .org b { display: block; font-size: 12pt; color: #294b8a; }
.hdr .org span, .hdr .rt span { display: block; font-size: 7.5pt; color: #5a6475; font-family: Helvetica, Arial, sans-serif; margin-top: 2pt; }
.hdr .rt { position: absolute; right: 0; top: 8pt; text-align: right; }
.hdr .rt b { display: block; font-size: 8.5pt; color: #294b8a; white-space: pre; }
.ftr { position: absolute; left: 42pt; right: 42pt; top: 795pt; border-top: 0.75pt solid #cfd8ea; padding-top: 8pt;
  font-size: 7.5pt; color: #5a6475; font-family: Helvetica, Arial, sans-serif; }
.ftr b { position: absolute; right: 0; top: 8pt; color: #294b8a; }
.body { position: absolute; left: 42pt; right: 41.5pt; top: 69pt; height: 718pt; overflow: hidden; }
.band { background: #294b8a; color: #fff; border-radius: 4pt; padding: 14pt 18pt 12pt; margin-bottom: 13pt; }
.band .eyebrow { font-size: 8pt; font-weight: bold; letter-spacing: 2.2pt; text-transform: uppercase; }
.band h1 { font-size: 20pt; margin: 9pt 0 11pt; line-height: 1.15; }
.band .meta { display: flex; border-top: 0.75pt solid #fff; padding-top: 9pt; }
.band .meta div { padding-right: 12pt; }
.band .meta div + div { border-left: 0.75pt solid #fff; padding-left: 12pt; }
.band .meta div:nth-child(1) { width: 127pt; } .band .meta div:nth-child(2) { width: 127pt; }
.band .meta span { display: block; font-size: 7.4pt; letter-spacing: 1pt; text-transform: uppercase; margin-bottom: 4pt; }
.band .meta b { font-size: 10pt; }
.sec { display: flex; align-items: center; border-bottom: 0.75pt solid #cfd8ea; padding-bottom: 6pt; margin: 0 0 7pt; }
.sec .n { width: 18pt; height: 18pt; background: #294b8a; color: #fff; font-size: 9pt; font-weight: bold;
  border-radius: 2pt; display: flex; align-items: center; justify-content: center; margin-right: 8pt; }
.sec h2 { font-size: 12.5pt; color: #1d3768; }
.blk { margin-bottom: 11pt; }
p { font-size: 10.6pt; line-height: 1.38; margin-bottom: 5pt; }
p b, li b { color: #111827; }
h3 { font-size: 10.2pt; color: #294b8a; margin: 6pt 0 3pt; }
ul { list-style: none; }
li { position: relative; padding-left: 16pt; font-size: 10.4pt; line-height: 1.3; margin-bottom: 2.6pt; }
li::before { content: ""; position: absolute; left: 4pt; top: 5.2pt; width: 3pt; height: 3pt; border-radius: 50%; background: #294b8a; }
code { font-family: Menlo, monospace; font-size: 0.86em; background: #eef2f9; color: #1d3768; padding: 0 2pt; border-radius: 2pt; }
.cards { display: flex; gap: 8pt; }
.card { flex: 1; background: #fff; border: 0.75pt solid #cfd8ea; border-radius: 4pt; padding: 9pt 10pt 8pt; }
.card.soft { background: #f6f8fc; }
.card h4 { font-size: 9.6pt; color: #294b8a; margin-bottom: 6pt; }
.card li { font-size: 9.4pt; padding-left: 13pt; margin-bottom: 2.6pt; }
.card li::before { left: 2pt; top: 4.6pt; }
.card .lead { font-size: 9.6pt; color: #5a6475; margin-bottom: 4pt; }
.dsbar { display: flex; gap: 0; background: #f6f8fc; border: 0.75pt solid #cfd8ea; border-radius: 4pt; margin-bottom: 7pt; }
.dsbar div { flex: 1; padding: 7pt 10pt; font-size: 9.6pt; }
.dsbar div + div { border-left: 0.75pt solid #cfd8ea; }
.dsbar span { display: block; font-size: 7.2pt; letter-spacing: 1pt; color: #5a6475; text-transform: uppercase; margin-bottom: 2pt; }
.dsbar b { color: #1d3768; }
table { width: 100%; border-collapse: collapse; font-size: 9.4pt; }
th { text-align: left; background: #294b8a; color: #fff; font-size: 8pt; letter-spacing: .6pt; text-transform: uppercase; padding: 4pt 8pt; }
td { padding: 2.4pt 8pt; border-bottom: 0.75pt solid #e3e8f2; vertical-align: top; line-height: 1.3; }
td:first-child { width: 128pt; }
td code { font-size: 8.6pt; }
tr:nth-child(even) td { background: #f9fafd; }
.rule { background: #eef2fb; border-left: 3pt solid #294b8a; border-radius: 0 4pt 4pt 0; padding: 10pt 14pt 8pt; }
.rule .eyebrow { font-size: 7.6pt; font-weight: bold; color: #294b8a; letter-spacing: 2pt; margin-bottom: 5pt; }
.rule .head { font-size: 11pt; font-weight: bold; color: #1d3768; line-height: 1.35; margin-bottom: 5pt; }
.rule p { margin-bottom: 2pt; }
.note { background: #f6f8fc; border: 0.75pt solid #cfd8ea; border-radius: 4pt; padding: 10pt 14pt; font-size: 10.6pt; line-height: 1.4; }
.it { font-style: italic; color: #5a6475; font-size: 10.6pt; margin-top: 2pt; }
#overflow { color: red; font-size: 30pt; position: absolute; top: 0; left: 0; }
"""

def md(s):
    """Escape, then **bold** and `code`."""
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", s)

def ul(items, cls=""):
    return f'<ul class="{cls}">' + "".join(f"<li>{md(i)}</li>" for i in items) + "</ul>"

def sec(n, title, inner):
    return f'<div class="blk"><div class="sec"><div class="n">{n:02d}</div><h2>{title}</h2></div>{inner}</div>'

def chrome(pid, page, total):
    hdr = (f'<div class="hdr"><img src="{LOGO}"><div class="org"><b>T.I.M.E.</b>'
           f'<span>Triumphant Institute of Management Education Pvt. Ltd.</span></div>'
           f'<div class="rt"><b>Generative AI  |  {pid}</b><span>Placement Training Programme</span></div></div>')
    ftr = (f'<div class="ftr">Prepared by Dineshkumar  |  T.I.M.E. Placement Training'
           f'<b>Page {page} of {total}</b></div>')
    return hdr, ftr

def build(p):
    pid = f"AI-{p['id']:02d}"
    num = f"{p['id']:02d}"
    # ---------- page 1 ----------
    band = (f'<div class="band"><div class="eyebrow">Generative AI · Mini-Project {num}</div>'
            f'<h1>{md(p["title"])}</h1><div class="meta">'
            f'<div><span>Assignment ID</span><b>{pid}</b></div>'
            f'<div><span>Duration</span><b>3 Hours</b></div>'
            f'<div><span>Tech Stack</span><b>Streamlit · {LLM_API} · Pandas</b></div></div></div>')
    objective = (f'<p>Design and develop a <b>{md(p["title"])}</b> {md(p["obj"])}</p>'
                 f'<p>{md(p["obj2"])}</p>')
    rows = "".join(f"<tr><td><code>{html.escape(c)}</code></td><td>{md(d)}</td></tr>" for c, d in p["cols"])
    dataset = (f'<div class="dsbar"><div><span>File name</span><b>{html.escape(p["csv"])}</b></div>'
               f'<div><span>Minimum rows</span><b>{p["rows"]}</b></div>'
               f'<div><span>Source</span><b>Synthetic or public (e.g., Kaggle)</b></div></div>'
               f'<table><tr><th>Column</th><th>Description</th></tr>{rows}</table>')
    func = ("<h3>CSV Upload &amp; Data Handling</h3>" + ul(
                ["Upload the CSV with `st.file_uploader` and preview it with `st.dataframe`",
                 "Validate required columns; show a clear error for a wrong or empty file"] + p["data"]) +
            f"<h3>AI Features ({LLM_API})</h3>" + ul(p["ai"]) +
            "<h3>Output &amp; Display</h3>" + ul(p["out"]))
    total = 2
    h, f = chrome(pid, 1, total)
    page1 = (f'<div class="page">{h}<div class="body">{band}'
             + sec(1, "Objective", objective)
             + sec(2, "Dataset (CSV)", dataset)
             + sec(3, "Functional Requirements", func)
             + f'</div>{f}</div>')
    # ---------- page 2 ----------
    rule = (f'<div class="rule"><div class="eyebrow">CRITICAL AI RULE</div>'
            f'<div class="head">{md(p["rule"][0])}</div><p>{md(p["rule"][1])}</p></div>')
    tech = ul([
        f"Build the UI with **Streamlit** (`app.py`); call the LLM only through the **{LLM_API}**",
        f"Read `{LLM_KEY}` from `st.secrets` or `.env`; a hardcoded or committed key is **not allowed**",
        "All counts, totals, averages and filters must be **computed with pandas**, never by the LLM",
        "Send only the rows and columns a prompt needs; never paste the whole CSV into a prompt",
        "Handle API errors, empty results and invalid AI output with clear messages in the UI",
    ])
    testing = ('<div class="cards">'
               '<div class="card soft"><h4>Testing &amp; Improvement</h4>' + ul([
                   "Run at least **10 test inputs**; record pass / fail in `test-log.md`",
                   f"Edge cases: {p['edge']}",
                   "Make **ONE** prompt change, re-test, and report honestly whether it helped",
               ]) + '</div><div class="card soft"><h4>Responsible AI</h4>' + ul(
                   p["rai"] + ["Upload no real personal or confidential data"]) + '</div></div>')
    sub = ('<div class="cards">'
           '<div class="card"><h4>GitHub Repository</h4>' + ul([
               "`app.py` and `requirements.txt`", "Sample CSV in `data/`",
               "`prompts/` with all prompts", "`.env.example`, no secrets", "Meaningful commit history"]) + '</div>'
           '<div class="card"><h4>Live Deployment</h4>' + ul([
               "Streamlit Community Cloud link",
               "API key in app Secrets, not code",
               "Runs end-to-end on the sample CSV"]) + '</div>'
           '<div class="card"><h4>README.md (Mandatory)</h4><div class="lead">The README file must include:</div>' + ul([
               "Problem and dataset source", "AI workflow and prompts", "Model name used",
               "Test results (pass / fail)", "Improvement and re-test",
               "Responsible AI checks", "Live app link"]) + '</div></div>')
    h, f = chrome(pid, 2, total)
    page2 = (f'<div class="page">{h}<div class="body">'
             + sec(4, "AI Rule (Critical)", rule)
             + sec(5, "Technical Constraints (Mandatory)", tech)
             + sec(6, "Testing &amp; Responsible AI", testing)
             + sec(7, "Submission Requirements (Strict)", sub)
             + sec(8, "Evaluation Note", f'<div class="note">{md(p["eval"])}</div>')
             + f'</div>{f}</div>')
    js = ("<script>document.querySelectorAll('.body').forEach(b=>{if(b.scrollHeight>b.clientHeight+1)"
          "{const d=document.createElement('div');d.id='overflow';d.textContent='OVERFLOW';b.parentNode.appendChild(d);}})</script>")
    return pid, (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>{pid}: {html.escape(p["title"])}</title>'
                 f'<style>{CSS}</style></head><body>{page1}{page2}{js}</body></html>')

def safe(name):
    return re.sub(r'[\\/:*?"<>|]', "-", name)

def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    want = {int(x) for x in sys.argv[2:]}
    ids = [p["id"] for p in PROJECTS]
    assert len(ids) == len(set(ids)), "duplicate ids"
    titles = [p["title"] for p in PROJECTS]
    assert len(titles) == len(set(titles)), "duplicate titles"
    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        for p in PROJECTS:
            if want and p["id"] not in want:
                continue
            pid, doc = build(p)
            src = Path(tmp) / f"{pid}.html"; src.write_text(doc, encoding="utf-8")
            raw = Path(tmp) / f"{pid}.pdf"
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                            f"--user-data-dir={tmp}/prof", f"--print-to-pdf={raw}", src.as_uri()],
                           check=True, capture_output=True)
            d = pymupdf.open(raw)
            text = "".join(pg.get_text() for pg in d)
            if d.page_count != 2 or "OVERFLOW" in text:
                bad.append((pid, d.page_count))
            d.set_metadata({"title": f"{pid}: {p['title']}", "author": "Dineshkumar, T.I.M.E.",
                            "subject": "Generative AI Mini-Projects", "creator": "T.I.M.E.",
                            "producer": "T.I.M.E.", "keywords": ""})
            d.save(out / f"{pid}-{safe(p['title'])}.pdf", garbage=3, deflate=True)
            print("ok", pid, p["title"])
    if bad:
        print("LAYOUT PROBLEMS:", bad); sys.exit(1)

if __name__ == "__main__":
    main()
