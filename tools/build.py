"""data/*.csv + paper/ + site/ -> docs/ (web page, article, widget data) and docs/article.pdf.  usage: build.py [--no-pdf]"""
import csv
import html
import json
import re
import shutil
import sys
from pathlib import Path
from markdown_it import MarkdownIt
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT/"sim"))
from foilcase import foil_points  # noqa: E402
DOCS, PAPER, SITE, DATA = ROOT/"docs", ROOT/"paper", ROOT/"site", ROOT/"data"
def read(n): return list(csv.DictReader(open(DATA/n, encoding="utf-8")))
CASES = {r["case"]: r for r in read("cases.csv")}; EST = read("short_foil_estimate.csv"); WIL = read("validation_wilson.csv")
def signed(v):                                       # change in wind: + windier, - calmer
    n = round(100*v); return "0%" if n == 0 else f"{n:+d}%".replace("-", "−")
def change(case, col):
    v = float(CASES[case][col]); return v if col == "speedup_under" else -v
def pct(case, col): return signed(change(case, col))
def load(case, col): return f"{float(CASES[case][col]):.0f}".replace("-", "−")
def est(length, pos, x, col="shelter"):
    r = next(r for r in EST if r["length_m"] == str(length) and r["position"] == pos.replace("_", " ") and float(r["distance_m"]) == float(x))
    return signed(float(r[col])*(1 if col == "speedup_under" else -1))
def md(head, rows): return "\n".join("| "+" | ".join(r)+" |" for r in [head, ["---"]+["---:"]*(len(head)-1)]+rows)
def t_length():
    R = []
    for lab, base, ss in (("Porous, 2.2 m up", "raised_g2.2_h2", (40, 20, 10, 5)), ("Porous, 3.7 m up", "raised_g3.7_h2", (20, 10)), ("Fence on the ground", "ground_h2", (40, 20, 10, 5))):
        for s in ("endless", *ss):
            c = f"lid120_{base}_inf" if s == "endless" else f"{base}_s{s}"
            R.append([lab, s if s == "endless" else f"{s} m", "blocked" if base == "ground_h2" else pct(c, "speedup_under"), pct(c, "shelter_10m"), pct(c, "shelter_30m"), load(c, "drag_N_per_m"), load(c, "moment_Nm_per_m")])
    f = "rng_foil_c2_a-15_L0"
    for s in ("endless", 20, 10):
        p = "endless" if s == "endless" else "middle"; R.append(["Foil, 2.2 m up", s if s == "endless" else f"{s} m (estimate)", est(s, p, 10, "speedup_under"), est(s, p, 10), est(s, p, 30), load(f, "drag_N_per_m"), load(f, "moment_Nm_per_m")])
    return md(["Design", "Length", "Passage", "10 m behind middle", "30 m behind middle", "Drag, N/m", "Moment, Nm/m"], R)
def t_answer():
    R = []
    for lab, c in (("Porous fence on the ground, 10 m long", "ground_h2_s10"), ("Porous screen raised 2.2 m, 10 m long", "raised_g2.2_h2_s10"), ("Porous screen raised 3.7 m, 10 m long", "raised_g3.7_h2_s10")):
        R.append([lab, "blocked" if c[0] == "g" else pct(c, "speedup_under"), pct(c, "shelter_10m"), pct(c, "shelter_30m"), load(c, "moment_Nm_per_m")])
    f = "rng_foil_c2_a-15_L0"; m = load(f, "moment_Nm_per_m")
    for lab, s, q, mm in (("Foil raised 2.2 m, endless", "endless", "endless", m), ("Foil raised 2.2 m, 10 m long (estimate)", 10, "middle", "up to "+m)): R.append([lab, est(s, q, 10, "speedup_under"), est(s, q, 10), est(s, q, 30), mm])
    return md(["Change in mean wind", "In the passage", "10 m behind", "30 m behind", "Overturning moment, Nm/m"], R)
def t_headroom():
    n = {"2.2": "rng_screen_h2_k2.4_L0", **{g: f"rng_scr_g{g}_h2_k2.4_L0" for g in ("3", "3.7", "4.5", "5.5")}}
    return md(["Headroom", "Passage", "10 m behind", "30 m behind", "Moment, Nm/m"], [[f"{g} m", pct(c, "speedup_under"), pct(c, "shelter_10m"), pct(c, "shelter_30m"), load(c, "moment_Nm_per_m")] for g, c in n.items()])
SECTIONS = [("Arch, 12% rise, level", "prof_arc1208_c2_a+0", "same"), ("Arch, 8% rise, level", "prof_arc0808_c2_a+0", "same"), ("NACA 4412, level", "prof_4412_c2_a+0", "prof_4412rev_c2_a+0"), ("NACA 4412, 8° down", "foil_g2.2_c2_a-8", "rev_g2.2_c2_a-8"), ("NACA 4412, 15° down", "foil_c2_a-15", "rev_g2.2_c2_a-15"), ("NACA 6412, 15° down", "prof_6412_c2_a-15", "not run"), ("NACA 0012, 15° down", "prof_0012_c2_a-15", "not run"), ("Flat plate, 15° down", "prof_arc0004_c2_a-15", "not run")]
def t_sections(rows=SECTIONS):
    f = lambda k: f"rng_{k}_L0"
    return md(["Section", "Passage", "Passage, wind reversed", "10 m behind", "Drag, N/m", "Uplift, N/m", "Moment, Nm/m"], [[a, pct(f(c), "speedup_under"), v if v in ("same", "not run") else pct(f(v), "speedup_under"), pct(f(c), "shelter_10m"), load(f(c), "drag_N_per_m"), load(f(c), "uplift_N_per_m"), load(f(c), "moment_Nm_per_m")] for a, c, v in rows])
def outline(case):
    q = re.search(r"(?:prof_(\w+)|foil(?:_g[\d.]+)?)_c2_a([+-]\d+)", case); pts = foil_points(2., float(q[2]), 0., profile=q[1] or "4412")[::3]
    return f'<svg class="shape" viewBox="-1.1 -.42 2.2 .84" aria-hidden="true"><path d="M{"L".join(f"{x:.3f} {-y:.3f}" for x, y in pts)}Z"/></svg>'
def sections_main():
    pick = [SECTIONS[i] for i in (0, 2, 3, 4)]; h = fragment(t_sections(pick))
    for lab, c, _ in pick: h = h.replace(f"<td>{lab}</td>", f"<td>{outline(c)}{lab}</td>")
    return h
NAMES = [("measured", "Measured"), ("RNGkEpsilon", "RNG k-ε (used here)"), ("realizableKE", "Realizable k-ε"), ("kEpsilon", "Standard k-ε"), ("kOmegaSST", "k-ω SST")]
def t_wilson():
    xs = sorted({float(r["distance_over_height"]) for r in WIL}); g = {(r["source"], float(r["distance_over_height"])): float(r["speed_ratio"]) for r in WIL}
    return md(["Source", *(f"{x:g}" for x in xs), "Mean error"], [[lab, *(f"{g[k, x]:.2f}" for x in xs), "" if k == "measured" else f"{sum(g[k, x]-g['measured', x] for x in xs)/len(xs):+.2f}".replace("-", "−")] for k, lab in NAMES])
TABLES = dict(answer=t_answer, length=t_length, headroom=t_headroom, sections=t_sections, wilson=t_wilson)
def bib():
    out = {}
    for m in re.finditer(r"@\w+\{(\w+),(.*?)\n\}", (PAPER/"references.bib").read_text(encoding="utf-8"), re.S): out[m[1]] = dict(re.findall(r"(\w+) = \{(.*?)\}(?=,|\s*$)", m[2], re.S))
    return out
def article_md():
    t = (PAPER/"article.md").read_text(encoding="utf-8"); B = bib(); order = []
    def cite(m):
        ks = re.findall(r"@(\w+)", m[0]); order.extend(k for k in ks if k not in order); return "["+", ".join(str(order.index(k)+1) for k in ks)+"]"
    t = re.sub(r"\[@[^\]]+\]", cite, t)
    def fill(m):
        a = m[1].split()
        if a[0] == "table": return "\n\n"+TABLES[a[1]]()
        if a[0] == "references": return "\n".join(f"{i}. {b['author'].replace(' and ', ', ')} ({b['year']}). {b['title']}. *{b['journal']}* {b['volume']}, {b['pages']}. [doi:{b['doi']}](https://doi.org/{b['doi'].replace('<', '%3C').replace('>', '%3E')}). {b['note']+'.' if 'note' in b else ''}".rstrip() for i, b in enumerate((B[k] for k in order), 1))
        return {"pct": pct, "abs": lambda *x: pct(*x).lstrip("+−"), "est": est}[a[0]](*a[1:])
    t = re.sub(r"\{\{(.+?)\}\}", fill, t); assert set(order) == set(B), "uncited or unknown reference"
    return t
def number_tables(t):
    n = [0]
    def f(m): n[0] += 1; return f"**Table {n[0]}.** "
    return re.sub(r"^Table: ", f, t, flags=re.M)
MD = MarkdownIt("commonmark").enable("table")
def esc(s): return re.sub(r"([\\#$*_`<>@~\[\]=+\-/])", r"\\\1", s)
def inline(ch):
    o = ""
    for k in ch:
        if k.type == "text": o += esc(k.content)
        elif k.type in ("strong_open", "em_open"): o += {"s": "#strong[", "e": "#emph["}[k.type[0]]
        elif k.type in ("strong_close", "em_close", "link_close"): o += "]"
        elif k.type == "link_open": o += f"#link({json.dumps(k.attrs['href'])})["
        elif k.type == "softbreak": o += " "
        elif k.type == "image": o += f"#figure(image({json.dumps('/docs/'+k.attrs['src'])}, width: 100%), caption: [{esc(k.content)}])"
        else: raise ValueError(k.type)
    return o
def typst_src(t):
    o = ['#set document(title: "Raised wind screens and foils as shelter", date: none)\n#set page(paper: "a4", margin: 22mm, numbering: "1", header: align(right, text(8pt, fill: rgb("#a33000"))[DRAFT 0.1, not peer reviewed]))\n#set text(size: 10pt, lang: "en")\n#set par(justify: true)\n#show heading: set block(above: 1.4em, below: .8em)\n#show link: underline\n#show table: set par(justify: false)\n']; toks = MD.parse(t); i = 0; lists = []; nc = 0
    while i < len(toks):
        k = toks[i]
        if k.type == "heading_open": o.append("\n"+"="*int(k.tag[1])+" ")
        elif k.type == "inline": o.append(inline(k.children))
        elif k.type in ("heading_close", "paragraph_close"): o.append("\n\n")
        elif k.type in ("bullet_list_open", "ordered_list_open"): lists.append("-" if k.type[0] == "b" else "+")
        elif k.type in ("bullet_list_close", "ordered_list_close"): lists.pop(); o.append("\n")
        elif k.type == "list_item_open":
            o.append(lists[-1]+" "); j = i+1
            while toks[j].type != "list_item_close":
                if toks[j].type == "inline": o.append(inline(toks[j].children))
                j += 1
            o.append("\n"); i = j
        elif k.type == "table_open":
            nc = sum(x.type == "th_open" for x in toks[i:next(j for j in range(i, len(toks)) if toks[j].type == "thead_close")])
            o.append(f"#text(size: 8pt, table(columns: (1.7fr, {'1fr, '*(nc-1)}), align: (x, y) => if x == 0 {{ left }} else {{ right }}, stroke: (x, y) => (bottom: .4pt + luma(170)), inset: 4pt,\n")
        elif k.type in ("th_open", "td_open"): c = inline(toks[i+1].children); o.append(f"[{'#strong['+c+']' if k.type[1] == 'h' else c}], "); i += 1
        elif k.type == "table_close": o.append("))\n\n")
        i += 1
    return "".join(o)
def page(title, desc, body, nav, scripts=""):
    t = (SITE/"layout.html").read_text(encoding="utf-8")
    for a, b in (("TITLE", title), ("DESC", desc), ("BODY", body), ("SCRIPTS", scripts)): t = t.replace("{{"+a+"}}", b)
    return t.replace(f'href="{nav}"', f'href="{nav}" aria-current="page"', 1)
def fragment(t): return MD.render(t).replace("<table>", '<div class="scroll" tabindex="0"><table>').replace("</table>", "</table></div>")
def main():
    DOCS.mkdir(exist_ok=True); (DOCS/"data").mkdir(exist_ok=True); (DOCS/".nojekyll").touch()
    P = {}
    for r in read("profiles.csv"): P.setdefault(r["case"], {}).setdefault(r["position"], []).append([float(r["distance_m"]), float(r["shelter"])])
    num = lambda s: float(s) if re.fullmatch(r"-?\d+(\.\d+)?", s) and s else s
    js = [{**{k: (v if k in ("case", "section") else num(v)) for k, v in r.items() if v != ""}, "p": P[c]} for c, r in CASES.items() if not c.startswith(("foil_", "lid60", "lid240"))]
    e = [{k: num(v) for k, v in r.items()} for r in EST]
    (DOCS/"data/cases.js").write_text("window.RWS_CASES="+json.dumps(js, separators=(",", ":"), ensure_ascii=False)+";\nwindow.RWS_FOIL_EST="+json.dumps(e, separators=(",", ":"))+";\n", encoding="utf-8")
    for f in ("style.css", "widgets.js"): shutil.copy(SITE/f, DOCS/"assets"/f)
    t = number_tables(article_md())
    (DOCS/"article.html").write_text(page("Article: raised wind screens and foils as shelter", "Draft article: method, results, validation and limits of a CFD study of raised wind screens.", '<main class="article">'+'<p><a href="article.pdf">Download as PDF</a></p>'+fragment(t)+"</main>", "article.html"), encoding="utf-8")
    b = (SITE/"index.html").read_text(encoding="utf-8")
    b = b.replace("{{sections_main}}", sections_main())
    b = re.sub(r"\{\{table (\w+)\}\}", lambda m: fragment(TABLES[m[1]]()), b)
    b = re.sub(r"\{\{(pct|abs|est) (.+?)\}\}", lambda m: html.escape({"pct": pct, "abs": lambda *x: pct(*x).lstrip("+−"), "est": est}[m[1]](*m[2].split())), b); assert "{{" not in b
    (DOCS/"index.html").write_text(page("Can a raised screen shelter people downwind?", "An open simulation study of raised porous screens and aerofoils as wind shelter, with data to explore.", b, "index.html", '<script src="data/cases.js"></script><script src="data/fields.js"></script><script src="assets/widgets.js"></script>'), encoding="utf-8")
    if "--no-pdf" not in sys.argv:
        import typst
        s = PAPER/"article.typ"; s.write_text(typst_src(t), encoding="utf-8")
        try: typst.compile(str(s), output=str(DOCS/"article.pdf"), root=str(ROOT))
        finally: s.unlink()
if __name__ == "__main__": main()
