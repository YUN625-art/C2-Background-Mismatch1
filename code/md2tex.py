"""Convert en_manuscript.md to an elsarticle (Computers & Security) LaTeX file."""
import re, sys, os
from pathlib import Path
sys.path.insert(0, r"F:\JNCA\work")
from refs_ay import AY, SHORT

MODE = os.environ.get("TEXMODE", "review")
SRC = Path(r"F:\JNCA\paper\en_manuscript.md")
OUT = Path(r"F:\JNCA\paper\latex" + ("\\paper.tex" if MODE == "5p" else "\\paper_review.tex"))
md = SRC.read_text(encoding="utf-8")

title = md.splitlines()[0].lstrip("# ").strip()

# highlights
hl_block = md[md.index("Highlights"):md.index("## Abstract")]
highlights = [l[2:].strip() for l in hl_block.splitlines() if l.startswith("- ")]

# abstract
abs_block = md[md.index("## Abstract"):md.index("**Keywords:**")]
abstract = " ".join(p.strip() for p in abs_block.splitlines()[1:] if p.strip())
keywords = md[md.index("**Keywords:**"):].splitlines()[0].replace("**Keywords:**", "").strip()

# body: from Introduction to end, excluding References (we generate bibliography)
body = md[md.index("## 1. Introduction"):]

TOKENS = []
def tok(latex):
    TOKENS.append(latex)
    return f"\x01{len(TOKENS)-1}\x02"

# citations
def cite_repl(m):
    keys = re.findall(r"@([A-Za-z0-9_]+)", m.group(1))
    return tok("\\citep{" + ",".join(keys) + "}")

# narrative citations first
narr = [
    ("Sommer and Paxson [@SOMMER]", "Sommer and Paxson \\citep{SOMMER}"),
    ("Pendlebury et al. [@PENDLEBURY]", "Pendlebury et al. \\citep{PENDLEBURY}"),
    ("Arp et al. [@ARP]", "Arp et al. \\citep{ARP}"),
    ("Page's CUSUM [@PAGE]", "Page's CUSUM \\citep{PAGE}"),
    ("Lorden's lower bounds [@LORDEN]", "Lorden's lower bounds \\citep{LORDEN}"),
]
def protect(s):
    s = s.replace("\u2013", "--").replace("\u2014", "---")
    s = re.sub(r"\$([^$]+)\$", lambda m: tok("$" + m.group(1) + "$"), s)
    for a, b in narr:
        s = s.replace(a, tok(b))
    s = re.sub(r"\[(@[A-Za-z0-9_]+(?:\s*;\s*@[A-Za-z0-9_]+)*)\]", cite_repl, s)
    # math patterns
    pats = [
        (r"T·I_\{?mat\}?", r"$T\\cdot I_{\\mathrm{mat}}$"),
        (r"T·I_\{?unm\}?", r"$T\\cdot I_{\\mathrm{unm}}$"),
        (r"I_\{?unmatched\}?", r"$I_{\\mathrm{unmatched}}$"),
        (r"I_\{?unm\}?", r"$I_{\\mathrm{unm}}$"),
        (r"I_\{?matched\}?", r"$I_{\\mathrm{matched}}$"),
        (r"I_\{?mat\}?", r"$I_{\\mathrm{mat}}$"),
        (r"λ_\{?B\}?", r"$\\lambda_B$"),
        (r"λ_\{?C\}?", r"$\\lambda_C$"),
        (r"λ_\{?inj\}?", r"$\\lambda_{\\mathrm{inj}}$"),
        (r"λ_\{?total\}?", r"$\\lambda_{\\mathrm{total}}$"),
        (r"ρ_\{?inj\}?", r"$\\rho_{\\mathrm{inj}}$"),
        (r"ρ_\{?total\}?", r"$\\rho_{\\mathrm{total}}$"),
        (r"ρ0", r"$\\rho_0$"),
        (r"κ_c", r"$\\kappa_c$"),
        (r"ν̄_c", r"$\\bar{\\nu}_c$"),
        (r"ν̄", r"$\\bar{\\nu}$"),
        (r"d_\{?obs\}?", r"$d_{\\mathrm{obs}}$"),
        (r"i_\{?eff\}?", r"$i_{\\mathrm{eff}}$"),
        (r"P_d", r"$P_d$"),
        (r"P_B0", r"$P_{B0}$"),
        (r"P_B1", r"$P_{B1}$"),
        (r"10⁻³", r"$10^{-3}$"),
        (r"10⁻⁴", r"$10^{-4}$"),
        (r"10⁻²", r"$10^{-2}$"),
        (r"E₁", r"$E_1$"),
        (r"E\[τ\]", r"$E[\\tau]$"),
        (r"N_obs", r"$N_{\\mathrm{obs}}$"),
        (r"µs", r"$\\mu$s"),
        (r"ρ²", r"$\\rho^2$"),
        (r"λ_C²", r"$\\lambda_C^2$"),
        (r"ρ = λ_B/λ_C", r"$\\rho=\\lambda_B/\\lambda_C$"),
    ]
    for a, b in pats:
        s = re.sub(a, lambda m, b=b: tok(b.replace("\\\\", "\\")), s)
    # remaining greek/operators
    greek = {"ρ":r"\rho","λ":r"\lambda","μ":r"\mu","α":r"\alpha","β":r"\beta",
             "γ":r"\gamma","δ":r"\delta","θ":r"\theta","κ":r"\kappa","ν":r"\nu",
             "τ":r"\tau","Δ":r"\Delta","Λ":r"\Lambda","Σ":r"\Sigma","Φ":r"\Phi"}
    ops = {"≥":r"\geq","≤":r"\leq","≈":r"\approx","≠":r"\neq","×":r"\times",
           "·":r"\cdot","−":"-","±":r"\pm","∞":r"\infty","→":r"\to",
           "∈":r"\in","∑":r"\sum","∫":r"\int"}
    for ch, mac in greek.items():
        s = s.replace(ch, tok("$"+mac+"$"))
    for ch, mac in ops.items():
        s = s.replace(ch, tok("$"+mac+"$") if mac not in ("-",) else tok("-"))
    # superscript/subscript digits
    sup = {"²":"2","³":"3"}
    sub = {"₀":"0","₁":"1","₂":"2","₃":"3"}
    for ch, d in sup.items():
        s = s.replace(ch, tok("$^{"+d+"}$"))
    for ch, d in sub.items():
        s = s.replace(ch, tok("$_{"+d+"}$"))
    return s

def xref(s):
    s = re.sub(r"Table (\d+)", lambda m: tok("Table~\\ref{tab:" + m.group(1) + "}"), s)
    s = re.sub(r"Figure (\d+)", lambda m: tok("Figure~\\ref{fig:" + m.group(1) + "}"), s)
    s = re.sub(r"Section (\d+(?:\.\d+)?)", lambda m: tok("Section~\\ref{sec:" + m.group(1) + "}"), s)
    return s

def esc(s):
    s = s.replace("\\", "\\textbackslash{}")
    for a, b in [("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"),
                 ("_", r"\_"), ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"),
                 ("^", r"\textasciicircum{}")]:
        s = s.replace(a, b)
    return s

def tex(s):
    s = protect(s)
    s = esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s)
    def restore(m):
        return TOKENS[int(m.group(1))]
    s = re.sub("\x01(\\d+)\x02", restore, s)
    return s

lines = body.splitlines()
out = []
i = 0
in_itemize = in_enumerate = False
in_appendix = False

def close_lists():
    global in_itemize, in_enumerate
    if in_itemize:
        out.append("\\end{itemize}"); in_itemize = False
    if in_enumerate:
        out.append("\\end{enumerate}"); in_enumerate = False

while i < len(lines):
    line = lines[i].rstrip()
    if not line.strip():
        close_lists(); i += 1; continue

    if line.startswith("## References"):
        close_lists()
        out.append("%%BIB%%")
        i += 1
        while i < len(lines) and not lines[i].startswith("## Appendix"):
            i += 1
        continue

    # headings
    if line.strip().startswith("$$") and line.strip().endswith("$$"):
        close_lists()
        out.append("\\begin{equation}" + line.strip()[2:-2].strip() + "\\end{equation}")
        i += 1
        continue

    if line.startswith("## "):
        close_lists()
        h = line[3:].strip()
        if h.startswith("Appendix"):
            if not in_appendix:
                out.append("\\appendix"); in_appendix = True
            h2 = re.sub(r"^Appendix [A-D]\.\s*", "", h)
            out.append("\\section{" + tex(h2) + "}")
            out.append("\\setcounter{table}{0}")
        elif h.startswith("Declarations"):
            out.append("\\section*{Declarations}")
        elif h.startswith(("CRediT", "Declaration of competing", "Funding", "Data availability", "Declaration of generative")):
            out.append("\\section*{" + tex(h) + "}")
        else:
            mnum = re.match(r"^(\d+)\.", h)
            h2 = re.sub(r"^\d+\.\s*", "", h)
            out.append("\\section{" + tex(h2) + "}" + (("\\label{sec:" + mnum.group(1) + "}") if mnum else ""))
        i += 1; continue
    if line.startswith("### "):
        close_lists()
        h = line[4:].strip()
        mnum = re.match(r"^(\d+\.\d+)", h)
        h2 = re.sub(r"^\d+\.\d+\s*", "", h)
        out.append("\\subsection{" + tex(h2) + "}" + (("\\label{sec:" + mnum.group(1) + "}") if mnum else ""))
        i += 1; continue

    # figure: ![alt](path) followed by caption
    m = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", line)
    if m:
        close_lists()
        path = m.group(2)
        alt = m.group(1)
        fnum = re.search(r"Figure (\d+)", alt)
        j = i + 1
        while j < len(lines) and not lines[j].strip():
            j += 1
        cap = ""
        if j < len(lines) and lines[j].startswith("**Figure"):
            cap = re.sub(r"^\*\*Figure \d+\.\*\*\s*", "", lines[j].strip())
            i = j + 1
        else:
            i += 1
        base = path.split("/")[-1].replace(".png", "")
        widths = {"fig2": 0.92, "fig1": 0.72, "fig3": 0.72, "fig4": 0.90, "fig5": 0.80}
        w = widths.get(base, 0.85)
        if MODE == "5p":
            wide = base in {"fig1"}
            fenv = "figure*" if wide else "figure"
            wstr = "\\textwidth" if wide else "\\columnwidth"
        else:
            fenv = "figure"
            wstr = str(w) + "\\textwidth"
        out.append("\\begin{" + fenv + "}[!ht]\\centering")
        out.append("\\includegraphics[width=" + wstr + "]{figs/" + base + ".pdf}")
        out.append("\\caption{" + tex(cap) + "}" + (("\\label{fig:" + fnum.group(1) + "}") if fnum else ""))
        out.append("\\end{" + fenv + "}")
        continue

    # table caption + table
    if line.startswith("**Table"):
        close_lists()
        mcap = re.match(r"^\*\*Table ([A-Za-z0-9.]+)\.\s*(.*?)\*\*\s*$", line.strip())
        if mcap:
            tlabel, cap = mcap.group(1), mcap.group(2)
        else:
            tlabel, cap = "", re.sub(r"^\*\*Table [A-Za-z0-9.]+\.\s*", "", line.strip()).rstrip("*")
        # find table start
        j = i + 1
        while j < len(lines) and not lines[j].strip():
            j += 1
        if j < len(lines) and lines[j].lstrip().startswith("|"):
            rows = []
            while j < len(lines) and lines[j].strip().startswith("|"):
                rows.append(lines[j].strip()); j += 1
            cells0 = [c.strip() for c in rows[0].strip("|").split("|")]
            ncol = len(cells0)
            if str(tlabel) == "4":
                out.append("\\begin{table}[!ht]\\centering\\footnotesize\\setlength{\\tabcolsep}{3pt}")
                out.append("\\caption{" + tex(cap) + "}" + ("\\label{tab:" + str(tlabel) + "}" if tlabel else ""))
                out.append("\\par\\smallskip\\emph{(a) Detection and false-alarm proportions}\\par")
                out.append("\\begin{tabular}{@{}lcccc@{}}")
                out.append("\\toprule")
                out.append("Detector & B0 & B1 & B0 FAR & B1 FAR \\\\")
                out.append("\\midrule")
                for r in rows[2:]:
                    cells = [c.strip() for c in r.strip("|").split("|")]
                    if len(cells) < 9:
                        continue
                    out.append(" & ".join(tex(c) for c in cells[:5]) + " \\\\")
                out.append("\\bottomrule")
                out.append("\\end{tabular}")
                out.append("\\par\\smallskip")
                out.append("\\par\\smallskip\\emph{(b) Paired effects and RMST}\\par")
                out.append("\\begin{tabular}{@{}lcccc@{}}")
                out.append("\\toprule")
                out.append("Detector & $\\Delta P$ & 95\\% CI & RMST B0 & RMST B1 \\\\")
                out.append("\\midrule")
                for r in rows[2:]:
                    cells = [c.strip() for c in r.strip("|").split("|")]
                    if len(cells) < 9:
                        continue
                    out.append(" & ".join(tex(c) for c in [cells[0], cells[5], cells[6], cells[7], cells[8]]) + " \\\\")
                out.append("\\bottomrule")
                out.append("\\end{tabular}")
                out.append("\\end{table}")
                i = j
                continue
            spec = "l" + ">{\\centering\\arraybackslash}X" * (ncol - 1)
            if MODE == "5p":
                wide = False
                tenv = "table*" if wide else "table"
                twidth = "\\textwidth" if wide else "\\columnwidth"
            else:
                tenv = "table"
                twidth = "\\textwidth"
            size = "\\footnotesize" if str(tlabel) in {"5"} else "\\small"
            if str(tlabel) == "5":
                out.append("\\begin{table}[H]\\centering" + size + "\\setlength{\\tabcolsep}{1.5pt}")
            else:
                out.append("\\begin{" + tenv + ("}[t]\\centering" if tenv == "table*" else "}[!ht]\\centering") + size + "\\setlength{\\tabcolsep}{3pt}")
            out.append("\\caption{" + tex(cap) + "}" + ("\\label{tab:" + str(tlabel) + "}" if tlabel else ""))
            out.append("\\begin{tabularx}{" + twidth + "}{" + spec + "}")
            out.append("\\toprule")
            for k, r in enumerate(rows):
                if k == 1 and set(r.replace("|", "").replace("-", "").replace(":", "").strip()) == set():
                    continue
                cells = [c.strip() for c in r.strip("|").split("|")]
                cells += [""] * (ncol - len(cells))
                out.append(" & ".join(tex(c) for c in cells[:ncol]) + " \\\\")
                if k == 0:
                    out.append("\\midrule")
            out.append("\\bottomrule")
            out.append("\\end{tabularx}")
            out.append("\\end{" + tenv + "}")
            i = j
            continue

    # lists
    if line.startswith("- "):
        if not in_itemize:
            close_lists(); out.append("\\begin{itemize}"); in_itemize = True
        out.append("\\item " + tex(xref(line[2:].strip())))
        i += 1; continue
    if re.match(r"^\d+\.\s", line):
        if not in_enumerate:
            close_lists(); out.append("\\begin{enumerate}"); in_enumerate = True
        out.append("\\item " + tex(re.sub(r"^\d+\.\s", "", line)))
        i += 1; continue

    # paragraph: gather until blank/heading/table/figure/list
    close_lists()
    para = [line.strip()]
    j = i + 1
    while j < len(lines) and lines[j].strip() and not lines[j].startswith(("#", "|", "![", "**Table", "- ")) and not re.match(r"^\d+\.\s", lines[j]):
        para.append(lines[j].strip()); j += 1
    out.append(tex(xref(" ".join(para))) + "\n")
    i = j

body_tex = "\n".join(out)

def label(key):
    name, year = SHORT[key]
    return f"{name}({year})"

order = []
for m in re.finditer(r"@([A-Za-z0-9_]+)", md):
    k = m.group(1)
    if k in AY and k not in order:
        order.append(k)
for k in sorted(AY):
    if k not in order:
        order.append(k)
bib = []
for key in order:
    bib.append("\\bibitem{" + key + "} " + tex(AY[key]))
bib_tex = "\\begin{thebibliography}{99}\n" + "\n".join(bib) + "\n\\end{thebibliography}"
if os.environ.get("USEBIB", "1") == "1":
    body_tex = body_tex.replace("%%BIB%%", "{\\sloppy\n\\bibliographystyle{elsarticle-num}\n\\bibliography{references}\n}")
else:
    body_tex = body_tex.replace("%%BIB%%", bib_tex)

hl = "\n".join("\\item " + tex(h) for h in highlights)
doc = r"""\documentclass[preprint,11pt,number,sort&compress]{elsarticle}
\usepackage{fontspec}
\setmainfont{TeX Gyre Termes}
\usepackage{graphicx}
\usepackage{xurl}
\setlength{\parskip}{0pt}
\setlength{\textfloatsep}{8pt plus 2pt minus 2pt}
\setlength{\intextsep}{6pt plus 2pt minus 2pt}
\setlength{\bibsep}{0pt}
\usepackage{float}
\usepackage{flafter}
\usepackage{amsmath}
\usepackage{booktabs}
\usepackage{tabularx}
\usepackage{amssymb}
\usepackage{microtype}
\setcounter{topnumber}{3}
\setcounter{bottomnumber}{2}
\setcounter{totalnumber}{5}
\setcounter{dbltopnumber}{1}
\renewcommand{\topfraction}{0.90}
\renewcommand{\bottomfraction}{0.80}
\renewcommand{\textfraction}{0.08}
\renewcommand{\floatpagefraction}{0.85}
\renewcommand{\dbltopfraction}{0.90}
\renewcommand{\dblfloatpagefraction}{0.85}
\setlength{\textfloatsep}{10pt plus 2pt minus 2pt}
\setlength{\floatsep}{8pt plus 2pt minus 2pt}
\setlength{\intextsep}{8pt plus 2pt minus 2pt}
\setlength{\dbltextfloatsep}{10pt plus 2pt minus 2pt}
\setlength{\dblfloatsep}{8pt plus 2pt minus 2pt}
\usepackage{url}
\usepackage[hidelinks]{hyperref}

\journal{Computers \& Security}
\setlength{\emergencystretch}{2em}

\begin{document}
\pagestyle{plain}

\begin{frontmatter}

\title{""" + tex(title) + r"""}

\author{Xi Yao}
\author{Yan Feng\corref{cor1}}
\cortext[cor1]{Corresponding author.}
\ead{fyfy4528@163.com}
\author{Fuxing Wang}

\address{School of Information Science and Technology, Xizang University, Lhasa 850000, China}

\begin{abstract}
""" + tex(abstract) + r"""
\end{abstract}

\begin{keyword}
""" + tex(keywords).replace(";", " \\sep ") + r"""
\end{keyword}

\end{frontmatter}

""" + body_tex + r"""

\end{document}
"""
OUT.write_text(doc, encoding="utf-8")
if MODE == "5p":
    doc = doc.replace(r"\documentclass[preprint,11pt,number,sort&compress]{elsarticle}",
                      r"\documentclass[final,5p,times,twocolumn,number,sort&compress]{elsarticle}")
    doc = doc.replace("\\usepackage{fontspec}\n\\setmainfont{TeX Gyre Termes}\n", "")
    doc = doc.replace("\\begin{document}", "\\begin{document}\n\\setlength{\\emergencystretch}{2em}")
    OUT.write_text(doc, encoding="utf-8")
print("written", OUT, len(doc))
