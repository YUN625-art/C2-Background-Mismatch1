from pathlib import Path
p=Path(r"F:\JNCA\work\md2tex.py"); t=p.read_text(encoding="utf-8")
t=t.replace('OUT = Path(r"F:\\JNCA\\paper\\latex" + ("\\\\CoSec_5p.tex" if MODE == "5p" else "\\\\CoSec_Review.tex"))',
'OUT = Path(r"F:\\JNCA\\paper\\latex" + ("\\\\paper.tex" if MODE == "5p" else "\\\\paper_review.tex"))')
p.write_text(t,encoding="utf-8")
p=Path(r"F:\JNCA\work\postprocess_tex.py"); t=p.read_text(encoding="utf-8")
t=t.replace('text = re.sub(r"(?<!\\\\url\\{)(https?://[^\\s;)]*[^\\s;).,])", r"\\\\url{\\1}", text)',
'text = re.sub(r"\\\\url\\{(https?://[^}]*?)\\.\\}", r"\\\\url{\\1}", text)\ntext = re.sub(r"(?<!\\\\url\\{)(https?://[^\\s;)]*[^\\s;).,])", r"\\\\url{\\1}", text)')
p.write_text(t,encoding="utf-8")
print("ok")
