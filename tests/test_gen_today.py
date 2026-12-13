"""U4 static /today pages: one per union per pass per language, list before map, no model numbers, budgets."""
from __future__ import annotations

import gzip
import html
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location("gen_today", ROOT / "scripts" / "gen_today.py")
gt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gt)


def test_pages_for_every_union_and_language(tmp_path):
    out = tmp_path / "today"
    assert gt.main(["--dates", "2023-07-12", "--out", str(out)]) == 0
    unions = json.loads((ROOT / "app/public/data/print/unions.json").read_text())
    for u in unions:
        assert (out / u["slug"] / "2023-07-12" / "index.html").exists()
        assert (out / u["slug"] / "2023-07-12" / "en" / "index.html").exists()
        assert (out / u["slug"] / "index.html").exists()
    for f in ("index.html", "multi/index.html", "sw.js", "app.js"):
        assert (out / f).exists()

    page = (out / "gohaliabari" / "2023-07-12" / "index.html").read_text()
    assert page.index('class="rows"') < page.index('class="map"')               # list before the map
    assert page.count('class="row"') == 5
    assert "গোহালিয়াবাড়ী, পূর্ব তীর, ৬১.৩ কিমি" in page and "সারিয়াকান্দি" in page   # unverified: union, bank, km + key
    text = re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", page, flags=re.S)
    assert "%" not in text and "LOW" not in text                                  # no model numbers, no LOW tier
    assert 'href="/evidence"' in page                                             # footer link to the evidence page
    assert len(gzip.compress(page.encode())) <= 16 * 1024                         # HTML budget (DESIGN_SPEC 1.12)
    assert len(gzip.compress((out / "app.js").read_bytes())) <= 12 * 1024         # JS budget

    empty = (out / "aona" / "2023-07-12" / "index.html").read_text()
    assert 'class="row"' not in empty and "তালিকায় না থাকার মানে এই নয় যে জায়গাটি নিরাপদ" in empty

    data = json.loads((out / "gohaliabari" / "2023-07-12" / "data.json").read_text())
    assert len(data["bn"]["places"]) == 5 and data["en"]["places"][0]["place"].startswith("Gohaliabari, east bank, km ")


def test_share_link_rewrites_exist():
    cfg = (ROOT / "app" / "next.config.js").read_text()
    assert 'destination: "/today/:u/:d/index.html"' in cfg and 'q("u", U), q("d", D)' in cfg
    assert "/today/multi/index.html" in cfg


def test_field_check_pages(tmp_path):
    """Screen C: one page per union per language for the brief's pass; three answers; no name, GPS or photo."""
    out = tmp_path / "today"
    assert gt.main(["--dates", "2023-07-12", "--out", str(out)]) == 0
    fc = tmp_path / "field-check"
    unions = json.loads((ROOT / "app/public/data/print/unions.json").read_text())
    for u in unions:
        assert (fc / u["slug"] / "index.html").exists() and (fc / u["slug"] / "en" / "index.html").exists()
    for f in ("index.html", "fc.js", "sw.js"):
        assert (fc / f).exists()
    page = (fc / "gohaliabari" / "index.html").read_text()
    assert page.count('class="row"') == 5
    data = json.loads(re.search(r'<script id="d" type="application/json">(.*?)</script>', page, re.S).group(1))
    assert data["pass"] == "2023-07-12" and data["union"] == "Gohaliabari"
    js = (fc / "fc.js").read_text()
    for answer in ("eroding", "stable", "not_reached"):
        assert answer in js
    assert "geolocation" not in js and "getUserMedia" not in js and 'type="file"' not in page   # no GPS, no photo
    assert "maxlength=\"200\"" in js
    # the today page links to it, and the brief's /f/NN QR redirects to it
    assert 'href="/field-check/gohaliabari"' in (out / "gohaliabari" / "2023-07-12" / "index.html").read_text()
    cfg = (ROOT / "app" / "next.config.js").read_text()
    assert "/f/${u.code}" in cfg and "/field-check/${u.slug}" in cfg
    empty = (fc / "aona" / "index.html").read_text()
    assert 'class="row"' not in empty and "এবারের তালিকায় কোনো জায়গা নেই" in empty
    # honest about sync: there is no server endpoint yet, so the page must not promise sending
    en = html.unescape((fc / "gohaliabari" / "en" / "index.html").read_text())
    assert "isn't set up yet" in en and "will be sent when you" not in en + js
