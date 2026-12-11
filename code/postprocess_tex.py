"""Insert numbered display equations into the generated elsarticle source."""
from pathlib import Path
import sys

p = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"F:\JNCA\paper\latex\CoSec_Review.tex")
lines = p.read_text(encoding="utf-8").splitlines()
out = []
i = 0
while i < len(lines):
    l = lines[i]
    if l.startswith("I($\\lambda$0, $\\lambda$1)"):
        out += [r"\begin{equation}",
                r"I(\lambda_0,\lambda_1)=\lambda_1\ln\frac{\lambda_1}{\lambda_0}-(\lambda_1-\lambda_0).",
                r"\label{eq:kl}",
                r"\end{equation}"]
        i += 1
        continue
    if l.startswith("$I_{\\mathrm{unm}}$($\\mu$)"):
        out += [r"\begin{align}",
                r"I_{\mathrm{unm}}(\mu) &= (\lambda_B+\mu+\lambda_C)\ln\frac{\lambda_B+\mu+\lambda_C}{\lambda_B}-(\mu+\lambda_C),\label{eq:unm}\\",
                r"I_{\mathrm{mat}}(\mu) &= (\lambda_B+\mu+\lambda_C)\ln\frac{\lambda_B+\mu+\lambda_C}{\lambda_B+\mu}-\lambda_C.\label{eq:mat}",
                r"\end{align}",
                r"Equation~\eqref{eq:mat} is the matched information rate used below."]
        # skip the following blank + mat line
        i += 1
        while i < len(lines) and not lines[i].strip():
            i += 1
        if i < len(lines) and lines[i].startswith("$I_{\\mathrm{mat}}$($\\mu$)"):
            i += 1
        continue
    if l.strip().startswith("∂I_unm/∂") or l.strip().startswith("∂I_mat/∂"):
        out += [r"\begin{align}",
                r"\frac{\partial I_{\mathrm{unm}}}{\partial \mu} &= \ln(\lambda_B+\mu+\lambda_C)-\ln\lambda_B>0,\\",
                r"\frac{\partial I_{\mathrm{mat}}}{\partial \mu} &= \ln\frac{\lambda_B+\mu+\lambda_C}{\lambda_B+\mu}-\frac{\lambda_C}{\lambda_B+\mu}<0.",
                r"\end{align}"]
        i += 2
        while i < len(lines) and not lines[i].strip():
            i += 1
        continue
    if l.startswith("kl(1-$\\beta$, $\\alpha$)"):
        out += [r"\begin{equation}",
                r"\mathrm{kl}(1-\beta,\alpha)\le T\cdot I.",
                r"\label{eq:klbound}",
                r"\end{equation}"]
        i += 1
        continue
    if l.startswith("$T\\cdot I_{\\mathrm{mat}}$ = N\\_obs"):
        out += [r"\begin{equation}",
                r"D(\rho)=(\rho+1)\ln\left(1+\frac{1}{\rho}\right)-1,",
                r"\label{eq:D}",
                r"\end{equation}",
                r"and the information available in the window is",
                r"\begin{equation}",
                r"T\cdot I_{\mathrm{mat}}=N_{\mathrm{obs}}\,d_{\mathrm{obs}}(\rho)=\frac{T}{i}(\rho+1)\frac{D(\rho)}{\rho+1}=\frac{T}{i}D(\rho).",
                r"\label{eq:timat}",
                r"\end{equation}"]
        i += 1
        continue
    if l.startswith("At $\\rho$ = 5 the optimal test reaches 0.819") and "For large background" in l:
        head, tail = l.split("For large background,", 1)
        out.append(head + "For large background,")
        out += [r"\begin{equation}",
                r"I_{\mathrm{mat}}\approx\frac{\lambda_C^2}{2(\lambda_B+\mu)},\qquad I_{\mathrm{unmatched}}\approx\mu\ln\frac{\mu}{\lambda_B};",
                r"\label{eq:asym}",
                r"\end{equation}"]
        rest = tail.split("; this is", 1)
        out.append("this is" + rest[1] if len(rest) > 1 else "this is a classical asymptotic reading.")
        i += 1
        continue
    out.append(l)
    i += 1

import re
text = "\n".join(out) + "\n"
text = re.sub(r"\\url\{(https?://[^}]*?)\.\}", r"\\url{\1}", text)
text = re.sub(r"(?<!\\url\{)(https?://[^\s;)]*[^\s;).,])", r"\\url{\1}", text)
p.write_text(text, encoding="utf-8")
print("postprocessed", len(out))
