import re
import build
def test_no_placeholders_left(): assert "{{" not in build.article_md()
def test_draft_on_every_page():
    for p in ("index.html", "article.html"): assert "Draft 0.1" in (build.DOCS/p).read_text(encoding="utf-8")
def test_local_links_exist():
    for p in build.DOCS.glob("*.html"):
        for u in re.findall(r'(?:href|src)="([^"#]+)"', p.read_text(encoding="utf-8")):
            if not u.startswith(("http", "{{")): assert (build.DOCS/u).exists(), (p.name, u)
