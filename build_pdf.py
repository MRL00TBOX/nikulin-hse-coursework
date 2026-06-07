# -*- coding: utf-8 -*-
"""Build NIKULIN_HSE_COURSEWORK.pdf with GOST-style formatting."""
from __future__ import annotations
import base64, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SECTIONS = ROOT / "sections"
FIGS = ROOT / "figures"
HTML_OUT = ROOT / "NIKULIN_HSE_COURSEWORK.html"
PDF_OUT = ROOT / "NIKULIN_HSE_COURSEWORK.pdf"

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]

SECTION_FILES = [
    ("Introduction", "01_introduction.tex"),
    ("Literature Review and Comparative Analysis of Methods", "02_literature.tex"),
    ("Problem Statement and Business Goals", "03_problem.tex"),
    ("Stage 1 Baseline Recap", "04_baseline.tex"),
    ("Dataset Description", "05_dataset.tex"),
    ("Stage 2 Methodology", "06_methodology.tex"),
    ("Experimental Results", "07_results.tex"),
    ("Agentic RAG Architecture", "08_agentic.tex"),
    ("Threats to Validity", "09_threats.tex"),
    ("Conclusion", "10_conclusion.tex"),
    ("Future Work", "11_future_work.tex"),
]

BIB = [
    ("lewis2020rag", "Lewis P., Perez E., Piktus A. et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks // arXiv:2005.11401. — 2020."),
    ("gao2024ragsurvey", "Gao Y., Xiong Y., Gao X. et al. Retrieval-Augmented Generation for Large Language Models: A Survey // arXiv:2312.10997. — 2024."),
    ("chroma2024", "Chroma: An open-source embedding database. — URL: https://www.trychroma.com (дата обращения: 01.06.2026)."),
    ("langgraph2024", "LangChain AI. LangGraph: Building Agentic Applications. — URL: https://github.com/langchain-ai/langgraph (дата обращения: 01.06.2026)."),
    ("qwen25_2024", "Qwen Team. Qwen2.5: A Party of Foundation Models. — URL: https://qwenlm.github.io/blog/qwen2.5 (дата обращения: 01.06.2026)."),
    ("nogueira2019passage", "Nogueira R., Cho K. Passage Re-ranking with BERT // arXiv:1901.04085. — 2019."),
    ("robertson2009bm25", "Robertson S., Zaragoza H. The Probabilistic Relevance Framework: BM25 and Beyond // Foundations and Trends in Information Retrieval. — 2009. — Vol. 3, No. 4. — P. 333–389."),
    ("manning2008ir", "Manning C. D., Raghavan P., Schütze H. Introduction to Information Retrieval. — Cambridge University Press, 2008. — 482 p."),
    ("karpukhin2020dpr", "Karpukhin V., Oguz B., Min S. et al. Dense Passage Retrieval for Open-Domain Question Answering // Proc. EMNLP. — 2020. — P. 6769–6781."),
    ("reimers2019sbert", "Reimers N., Gurevych I. Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks // Proc. EMNLP-IJCNLP. — 2019. — P. 3982–3992."),
    ("vaswani2017attention", "Vaswani A., Shazeer N., Parmar N. et al. Attention Is All You Need // Proc. NeurIPS. — 2017. — P. 5998–6008."),
    ("e5_2024", "Wang L., Yang N., Huang X. et al. Multilingual E5 Text Embeddings: A Technical Report // arXiv:2402.05672. — 2024."),
    ("bge_m3_2024", "Chen J., Xiao S., Zhang P. et al. BGE M3-Embedding: Multi-Lingual, Multi-Functionality, Multi-Granularity Text Embeddings Through Self-Knowledge Distillation // arXiv:2402.03216. — 2024."),
    ("khattab2020colbert", "Khattab O., Zaharia M. ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT // Proc. SIGIR. — 2020. — P. 39–48."),
    ("ragas2023", "Es S., James J., Espinosa-Anke L., Schockaert S. RAGAS: Automated Evaluation of Retrieval Augmented Generation // arXiv:2309.15217. — 2023."),
    ("ji2023hallucination", "Ji Z., Lee N., Frieske R. et al. Survey of Hallucination in Natural Language Generation // ACM Computing Surveys. — 2023. — Vol. 55, No. 12."),
    ("schick2023toolformer", "Schick T., Dwivedi-Yu J., Dessì R. et al. Toolformer: Language Models Can Teach Themselves to Use Tools // arXiv:2302.04761. — 2023."),
    ("yao2023react", "Yao S., Zhao J., Yu D. et al. ReAct: Synergizing Reasoning and Acting in Language Models // Proc. ICLR. — 2023."),
    ("edge2024graphrag", "Edge D., Trinh H., Cheng N. et al. From Local to Global: A GraphRAG Approach to Query-Focused Summarization // arXiv:2404.16130. — 2024."),
    ("ollama2024", "Ollama: Run large language models locally. — URL: https://ollama.com (дата обращения: 01.06.2026)."),
    ("hse_dsba", "HSE University. Bachelor's Programme «Data Science and Business Analytics». — URL: https://www.hse.ru/ba/dsba (дата обращения: 01.06.2026)."),
    ("hse_admission2026", "НИУ ВШЭ. Правила приёма на 2025/26 учебный год. — URL: https://www.hse.ru/info/admission (дата обращения: 01.06.2026)."),
]
BIB_KEYS = [k for k, _ in BIB]
BIB_MAP = dict(BIB)

ref_map: dict[str, tuple[str, str]] = {}

def prepass(body: str) -> None:
    tab_n = fig_n = sec_n = 0
    sub_n = 0
    for m in re.finditer(r"\\label\{((tab|fig|sec):[^}]+)\}", body):
        key, kind = m.group(1), m.group(2)
        if kind == "tab":
            tab_n += 1
            ref_map[key] = ("Table", str(tab_n))
        elif kind == "fig":
            fig_n += 1
            ref_map[key] = ("Figure", str(fig_n))

SEC_LABELS = {
    "sec:intro": "1", "sec:lit": "2", "sec:problem": "3", "sec:baseline": "4",
    "sec:dataset": "5", "sec:method": "6", "sec:results": "7", "sec:agentic": "8",
    "sec:threats": "9", "sec:conclusion": "10", "sec:future": "11",
}

def _esc(s): return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

def _math(s):
    rep = {r"\geq":"≥", r"\leq":"≤", r"\times":"×", r"\pm":"±",
           r"\rightarrow":"→", r"\to":"→", r"\checkmark":"✓",
           r"\approx":"≈", r"\cdot":"·", r"\ldots":"…", r"\%":"%"}
    for k,v in rep.items(): s = s.replace(k,v)
    s = re.sub(r"_\{([^}]*)\}", r"<sub>\1</sub>", s)
    s = re.sub(r"\^\{([^}]*)\}", r"<sup>\1</sup>", s)
    return s

def inline(s: str) -> str:
    s = s.replace(r"\&","\x00A").replace(r"\%","%").replace(r"\_","\x00U")
    s = s.replace(r"\#","#").replace(r"\$","\x00D").replace(r"\{","\x00L").replace(r"\}","\x00R")
    s = _esc(s)
    s = re.sub(r"\$([^$]*)\$", lambda m: _math(m.group(1)), s)
    for _ in range(3):
        s = re.sub(r"\\texttt\{([^{}]*)\}", r"<code>\1</code>", s)
        s = re.sub(r"\\emph\{([^{}]*)\}", r"<em>\1</em>", s)
        s = re.sub(r"\\textit\{([^{}]*)\}", r"<em>\1</em>", s)
        s = re.sub(r"\\textbf\{([^{}]*)\}", r"<strong>\1</strong>", s)
        s = re.sub(r"\\text\{([^{}]*)\}", r"\1", s)
        s = re.sub(r"\\url\{([^{}]*)\}",
                   lambda m: f"<a href='{m.group(1)}'>{m.group(1)}</a>", s)
    def cite_sub(m):
        nums = []
        for k in m.group(1).split(","):
            k = k.strip()
            if k in BIB_KEYS: nums.append(str(BIB_KEYS.index(k)+1))
        return "[" + ", ".join(nums) + "]"
    s = re.sub(r"\\cite\{([^}]+)\}", cite_sub, s)
    def ref_sub(m):
        key = m.group(1)
        if key in ref_map: return ref_map[key][1]
        if key in SEC_LABELS: return SEC_LABELS[key]
        return "?"
    s = re.sub(r"\\ref\{([^}]+)\}", ref_sub, s)
    s = re.sub(r"\\label\{[^}]+\}", "", s)
    s = _math(s)
    s = s.replace("~"," ").replace("---","—").replace("--","–")
    s = s.replace("``","“").replace("''","”").replace("`","‘")
    s = s.replace(r"\,"," ").replace(r"\ "," ").replace("\\\\","<br>")
    s = s.replace("\x00A","&amp;").replace("\x00D","$")
    s = s.replace("\x00L","{").replace("\x00R","}").replace("\x00U","_")
    return s

def b64_img(p): return f"data:image/png;base64,{base64.b64encode(p.read_bytes()).decode('ascii')}"

def convert_tabular(body):
    body = body.replace(r"\toprule","\x00T").replace(r"\midrule","\x00M").replace(r"\bottomrule","\x00B")
    rows=[]
    for raw in re.split(r"\\\\", body):
        raw = raw.strip()
        if not raw: continue
        cls = []
        if "\x00T" in raw: cls.append("rule-top")
        if "\x00M" in raw: cls.append("rule-mid")
        if "\x00B" in raw: cls.append("rule-bot")
        raw = raw.replace("\x00T","").replace("\x00M","").replace("\x00B","").strip()
        if not raw:
            rows.append(("__R__",cls)); continue
        cells=[]
        for cell in raw.split("&"):
            cell = cell.strip()
            mc = re.match(r"\\multicolumn\{(\d+)\}\{[^}]*\}\{(.*)\}$", cell)
            if mc: cells.append((int(mc.group(1)), inline(mc.group(2))))
            else:  cells.append((1, inline(cell)))
        rows.append((cells,cls))
    out=["<table class='data'>"]; pending=[]
    for it, cls in rows:
        if it == "__R__": pending += cls; continue
        rc = " ".join(dict.fromkeys(pending+cls)); pending=[]
        tds = "".join(f"<td colspan='{s}'>{t}</td>" if s>1 else f"<td>{t}</td>" for s,t in it)
        out.append(f"<tr class='{rc}'>{tds}</tr>")
    out.append("</table>")
    return "\n".join(out)

def convert_table_env(block):
    cap = ""
    cm = re.search(r"\\caption\{(.*?)\}\s*(?:\\label|$|\n)", block, re.S)
    lm = re.search(r"\\label\{([^}]+)\}", block)
    label = ""
    if lm:
        kn = ref_map.get(lm.group(1))
        if kn: label = f"{kn[0]} {kn[1]}"
    if cm: cap = inline(re.sub(r"\s+"," ", cm.group(1)).strip())
    tm = re.search(r"\\begin\{tabular\}\{[^}]*\}(.*?)\\end\{tabular\}", block, re.S)
    table_html = convert_tabular(tm.group(1)) if tm else ""
    capnum = f"<strong>{label}.</strong> " if label else ""
    return f"<div class='tablewrap'><div class='caption top'>{capnum}{cap}</div>{table_html}</div>"

def convert_figure_env(block):
    cap = ""
    cm = re.search(r"\\caption\{(.*?)\}\s*(?:\\label|\\end|$)", block, re.S)
    lm = re.search(r"\\label\{([^}]+)\}", block)
    kn = ref_map.get(lm.group(1)) if lm else None
    label = f"{kn[0]} {kn[1]}" if kn else ""
    if cm: cap = inline(re.sub(r"\s+"," ", cm.group(1)).strip())
    capnum = f"<strong>{label}.</strong> " if label else ""
    im = re.search(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", block)
    if im:
        p = (ROOT / im.group(1)).resolve()
        if p.exists():
            return f"<figure><img src='{b64_img(p)}'><figcaption>{capnum}{cap}</figcaption></figure>"
    return f"<figure><figcaption>{capnum}{cap}</figcaption></figure>"

def convert_list(block, tag):
    items = re.split(r"\\item", block)[1:]
    lis = "".join(f"<li>{inline(it.strip())}</li>" for it in items if it.strip())
    return f"<{tag}>{lis}</{tag}>"

def convert_paragraphs(text):
    blocks = re.split(r"\n\s*\n", text)
    html=[]
    for b in blocks:
        b = b.strip()
        if not b: continue
        sub = re.match(r"\\subsection\*?\{(.*?)\}(.*)", b, re.S)
        if sub:
            html.append(f"<h3>{inline(sub.group(1))}</h3>")
            rest = sub.group(2).strip()
            if rest: html.append(f"<p>{inline(rest)}</p>")
            continue
        par = re.match(r"\\paragraph\{(.*?)\}(.*)", b, re.S)
        if par:
            html.append(f"<p><strong>{inline(par.group(1))}</strong> {inline(par.group(2).strip())}</p>")
            continue
        html.append(f"<p>{inline(b)}</p>")
    return "\n".join(html)

def convert_body(tex):
    tex = re.sub(r"(?<!\\)%.*","",tex)
    out=[]; pos=0
    env_re = re.compile(r"\\begin\{(table|figure|itemize|enumerate)\}(?:\[[^\]]*\])?(.*?)\\end\{\1\}", re.S)
    for m in env_re.finditer(tex):
        out.append(convert_paragraphs(tex[pos:m.start()]))
        env, body = m.group(1), m.group(2)
        if env == "table": out.append(convert_table_env(m.group(0)))
        elif env == "figure": out.append(convert_figure_env(m.group(0)))
        elif env == "itemize": out.append(convert_list(body, "ul"))
        elif env == "enumerate": out.append(convert_list(body, "ol"))
        pos = m.end()
    out.append(convert_paragraphs(tex[pos:]))
    return "\n".join(x for x in out if x.strip())

CSS = """
@page { size: A4; margin: 20mm 15mm 20mm 30mm; }
@page :first { margin: 20mm 15mm 20mm 30mm; }
* { box-sizing: border-box; }
body { font-family: 'Times New Roman', 'Liberation Serif', serif;
       font-size: 14pt; line-height: 1.5; color: #000;
       text-align: justify; }

.titlepage { text-align: center; height: 247mm;
             display: flex; flex-direction: column;
             justify-content: center; page-break-after: always; }
.titlepage .uni { font-variant: small-caps; font-size: 16pt; letter-spacing: .5px; }
.titlepage .fac { font-size: 14pt; margin-top: 8px; }
.titlepage .title { font-size: 20pt; font-weight: bold; margin: 50px 0; line-height: 1.3; }
.titlepage .meta { text-align: right; width: 60%; margin-left: 40%;
                   font-size: 14pt; }
.titlepage .city { margin-top: 60px; font-size: 14pt; }

h1, h2, h3 { font-family: 'Times New Roman', serif; color: #000;
             text-align: left; }
h2 { font-size: 16pt; margin-top: 0; margin-bottom: 0.9em;
     page-break-after: avoid; page-break-before: always;
     font-weight: bold; }
h2.no-break { page-break-before: avoid; }
h3 { font-size: 14pt; margin-top: 1.0em; margin-bottom: 0.5em;
     font-weight: bold; page-break-after: avoid; }

p { text-indent: 1.25cm; text-align: justify; margin: 0;
    orphans: 2; widows: 2; }
code { font-family: 'Consolas', 'DejaVu Sans Mono', monospace;
       font-size: 0.86em; background: #f3f4f6; padding: 0 2px;
       border-radius: 3px; }
sub, sup { font-size: 0.72em; }
.abstract { margin: 0.5em 0 1.2em; }

.tablewrap { margin: 1.1em 0; page-break-inside: avoid;
             text-align: center; }
.tablewrap .caption.top { text-align: right; font-size: 12pt;
                          margin-bottom: 6px; color: #000; }
table.data { border-collapse: collapse; margin: 0 auto;
             font-size: 12pt; text-align: center; }
table.data td { padding: 4px 10px; text-align: center;
                vertical-align: middle; }
table.data td:first-child { text-align: left; }
table.data tr.rule-top td { border-top: 1.5px solid #000; }
table.data tr.rule-mid td { border-top: 1px solid #000; }
table.data tr.rule-bot td { border-bottom: 1.5px solid #000; }

figure { margin: 1.2em auto; text-align: center;
         page-break-inside: avoid; }
figure img { max-width: 100%; }
figcaption { font-size: 12pt; color: #000; margin-top: 6px;
             text-align: center; }

ul, ol { margin: 0.6em 0 0.6em 0; padding-left: 2.2cm; }
li { margin: 0.25em 0; text-align: justify; }

.toc { page-break-after: always; padding: 0 1cm; }
.toc h2 { text-align: center; border: none;
          page-break-before: avoid; }
.toc table { width: 100%; border-collapse: collapse;
             font-size: 14pt; margin-top: 1.2em; }
.toc td { padding: 6px 0; vertical-align: bottom;
          line-height: 1.4; }
.toc td.toc-num { width: 2.4em; text-align: left;
                  padding-right: 0.3em; }
.toc td.toc-title { text-align: left; padding-right: 0.4em;
                    white-space: nowrap; }
.toc td.toc-leader {
   border-bottom: 1px dotted #000;
   width: 100%;
   position: relative; top: -4px;
}
.toc td.toc-page { width: 2.5em; text-align: right;
                   padding-left: 0.4em; }

.refs { font-size: 12pt; padding-left: 0; list-style: none;
        margin-top: 1em; }
.refs li { margin: 0.4em 0; text-align: justify;
           padding-left: 2em; text-indent: -2em; }
"""

def build_html(pages: dict[int, int] | None = None,
               ref_page: int | None = None) -> str:
    abs_en = (SECTIONS / "00_abstract.tex").read_text(encoding="utf-8")
    abs_ru = (SECTIONS / "00_annotation_ru.tex").read_text(encoding="utf-8")
    section_texts = [(t,(SECTIONS/f).read_text(encoding="utf-8")) for t,f in SECTION_FILES]
    prepass("\n".join(s for _,s in section_texts) + "\n" + abs_en + "\n" + abs_ru)

    parts = [f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>"]
    parts.append("""
<div class='titlepage'>
  <div class='uni'>National Research University<br>Higher School of Economics</div>
  <div class='fac'>Faculty of Computer Science<br>
    Bachelor's Programme &ldquo;Data Science and Business Analytics&rdquo;</div>
  <div class='title'>Development of an Intelligent Chatbot<br>
    for University Applicants Based on RAG Systems</div>
  <div style='font-size:14pt'>Course Project Report (final stage)</div>
  <div class='meta'>
    <strong>Fulfilled by the student:</strong><br>Group DSBA243, 2nd year<br>Nikulin Maksim<br><br>
    <strong>Scientific supervisor:</strong><br>Andreeva Darya Alexandrovna<br>
    Senior Neural Network Engineer<br>LLC &ldquo;IT X5 Technologies&rdquo;
  </div>
  <div class='city'>Moscow, 2026</div>
</div>""")

    parts.append("<h2 class='no-break'>Abstract</h2><div class='abstract'>" + convert_body(abs_en) + "</div>")
    parts.append("<h2>Annotation</h2><div class='abstract'>" + convert_body(abs_ru) + "</div>")

    if pages is None:
        pages = {i+1: "" for i in range(len(SECTION_FILES))}
    if ref_page is None:
        ref_page = ""
    toc_rows = "".join(
        f"<tr><td class='toc-num'>{i+1}.</td>"
        f"<td class='toc-title'>{t}</td>"
        f"<td class='toc-leader'></td>"
        f"<td class='toc-page'>{pages.get(i+1, '')}</td></tr>"
        for i,(t,_) in enumerate(SECTION_FILES)
    )
    toc_rows += (
        "<tr><td class='toc-num'></td>"
        "<td class='toc-title'>References</td>"
        f"<td class='toc-leader'></td><td class='toc-page'>{ref_page}</td></tr>"
    )
    parts.append(f"<div class='toc'><h2 class='no-break'>Contents</h2><table>{toc_rows}</table></div>")

    for i,(title, tex) in enumerate(section_texts, 1):
        parts.append(f"<h2>{i}. {inline(title)}</h2>")
        parts.append(convert_body(tex))

    refs = "".join(f"<li>{n+1}. {BIB_MAP[k]}</li>" for n,k in enumerate(BIB_KEYS))
    parts.append(f"<h2>References</h2><ol class='refs'>{refs}</ol>")

    parts.append("</body></html>")
    return "\n".join(parts)

def render_pdf(html_path: Path) -> None:
    chrome = next((c for c in CHROME_CANDIDATES if Path(c).exists()), None)
    if not chrome: raise SystemExit("No Chrome/Edge found.")
    url = html_path.resolve().as_uri()
    subprocess.run([chrome, "--headless=new", "--disable-gpu",
                    "--no-pdf-header-footer",
                    f"--print-to-pdf={PDF_OUT}", url],
                   check=True, timeout=180,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def discover_page_numbers() -> tuple[dict[int, int], int]:
    """Scan the rendered PDF page by page and find where each section
    heading starts. Section headings sit at the top of their page
    because of CSS page-break-before; the TOC page has them in dotted
    list form and is skipped."""
    out = subprocess.run(["pdftotext", "-layout", str(PDF_OUT), "-"],
                         capture_output=True, text=True, check=True).stdout
    pages = out.split("\x0c")
    toc_page = next((i + 1 for i, p in enumerate(pages)
                     if "Contents" in p and "1. Introduction" in p), None)
    sec_pages: dict[int, int] = {}
    ref_page = None
    for pageno, ptxt in enumerate(pages, 1):
        if pageno == toc_page:
            continue
        head_lines = [l for l in ptxt.splitlines()[:5] if l.strip()]
        head_blob = " ".join(head_lines)
        for i, (title, _) in enumerate(SECTION_FILES, 1):
            marker = f"{i}. {title}"
            if i not in sec_pages and marker in head_blob:
                sec_pages[i] = pageno
        if ref_page is None and head_blob.strip().startswith("References"):
            ref_page = pageno
    return sec_pages, ref_page or len(pages)


def main():
    html = build_html()
    HTML_OUT.write_text(html, encoding="utf-8")
    print(f"Pass 1: HTML written ({len(html)//1024} KB), rendering ...")
    render_pdf(HTML_OUT)

    pages, ref_page = discover_page_numbers()
    print(f"Pass 1: page map = {pages}, refs at {ref_page}")

    html = build_html(pages=pages, ref_page=ref_page)
    HTML_OUT.write_text(html, encoding="utf-8")
    render_pdf(HTML_OUT)
    print(f"Pass 2: PDF written ({PDF_OUT.stat().st_size//1024} KB)")

if __name__ == "__main__":
    main()
