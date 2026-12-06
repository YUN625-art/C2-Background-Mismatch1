# -*- coding: utf-8 -*-
import re, sys
from pathlib import Path
sys.path.insert(0, r"F:\JNCA\work")
from refs_ay import AY

def parse(s):
    doi = ""
    m = re.search(r"https?://doi\.org/(\S+?)\.?$", s)
    if m:
        doi = m.group(1).rstrip(".")
        s = s[:m.start()].rstrip()
    m = re.search(r",\s*(\d{4})\.\s", s)
    year = m.group(1)
    authors = s[:m.start()].rstrip(", ")
    rest = s[m.end():].strip()
    tm = re.search(r"\.\s+(?=[A-Z])", rest)
    if tm:
        title = rest[:tm.start()].strip()
        venue = rest[tm.end():].strip()
    else:
        title = rest
        venue = ""
    toks = [x.strip() for x in authors.split(",") if x.strip()]
    names = []
    i = 0
    while i + 1 < len(toks):
        names.append(toks[i] + ", " + toks[i+1])
        i += 2
    if i < len(toks):
        names.append(toks[i])
    return year, " and ".join(names), title, venue, doi

def esc(s):
    return s.replace("\\", r"\textbackslash{}").replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("\u2013", "--").replace("\u2014", "---")

def venue_fields(etype, venue):
    venue = venue.rstrip(".")
    pages = ""
    if etype == "inproceedings":
        m = re.match(r"^(.*?),\s*pp\.\s*([0-9–-]+)$", venue)
        if m:
            venue, pages = m.group(1), m.group(2)
        return venue, "", "", pages
    if etype == "article":
        m = re.match(r"^(.*?)\s+(\d+)(?:\s*\((\d+)\))?(?:,\s*([0-9–-]+))?$", venue)
        if m:
            return m.group(1), m.group(2) or "", m.group(3) or "", m.group(4) or ""
    return venue, "", "", ""

lines = []
for key in sorted(AY):
    year, author, title, venue, doi = parse(AY[key])
    if venue.startswith("In: "):
        etype, field = "inproceedings", "booktitle"
        venue = venue[4:]
    elif venue.lower().startswith("arxiv") or "preprint" in venue.lower() or "zenodo" in venue.lower():
        etype, field = "misc", "howpublished"
    else:
        etype, field = "article", "journal"
    venue, volume, number, pages = venue_fields(etype, venue)
    lines.append(f"@{etype}{{{key},")
    lines.append(f"  author = {{{esc(author)}}},")
    lines.append("  title = {{" + esc(title) + "}},")
    lines.append(f"  year = {{{year}}},")
    if venue:
        lines.append(f"  {field} = {{{esc(venue)}}},")
    if volume:
        lines.append(f"  volume = {{{volume}}},")
    if number:
        lines.append(f"  number = {{{number}}},")
    if pages:
        lines.append(f"  pages = {{{pages.replace('–','--')}}},")
    if doi:
        lines.append(f"  doi = {{{doi}}},")
    lines.append("}")
    lines.append("")

Path(r"F:\JNCA\paper\latex\references.bib").write_text("\n".join(lines), encoding="utf-8")
print("entries", len(AY))
