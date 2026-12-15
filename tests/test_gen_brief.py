"""U2 brief generator: freshness rules, refusal, Bangla reasons, page packing, QR length."""
from __future__ import annotations

import glob
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("gen_brief", ROOT / "scripts" / "gen_brief.py")
gb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gb)


@pytest.mark.parametrize("age,state", [(0, "fresh"), (14, "fresh"), (15, "stale"), (24, "stale"),
                                       (25, "verystale"), (28, "verystale"), (29, "expired"), (60, "expired")])
def test_freshness_bands(age, state):
    assert gb.freshness(age) == state


def test_refuses_after_28_days_and_writes_nothing(tmp_path):
    out = tmp_path / "brief"
    rc = gb.main(["--date", "2023-07-12", "--demo", "--asof", "2023-08-10", "--out", str(out)])
    assert rc == 3
    assert not out.exists() or not any(out.iterdir())


def test_demo_brief_places_every_listed_stretch(tmp_path):
    out = tmp_path / "brief"
    assert gb.main(["--date", "2023-07-12", "--demo", "--out", str(out)]) == 0
    idx = json.loads((out / "index.json").read_text())
    assert idx["n_listed"] == 20 and sum(u["n"] for u in idx["unions"]) == 20
    assert len(idx["unions"]) == 51
    g = json.loads((out / "gohaliabari.json").read_text())
    assert g["freshness"] == "fresh" and g["demo"] is True
    assert g["text"]["title"] == "নদীনেট — গোহালিয়াবাড়ী ইউনিয়ন, কালিহাতী"
    assert [p["n"] for p in g["places"]] == list(range(1, len(g["places"]) + 1))
    assert sorted(n for pg in g["pages"] for n in pg) == [p["n"] for p in g["places"]]
    assert all(p["place_bn"].startswith("গোহালিয়াবাড়ী, ") and p["place_bn"].endswith(" কিমি") for p in g["places"])  # unverified: union, bank, km
    # no Latin digits leak into the Bangla text
    assert not any(c.isascii() and c.isdigit() for p in g["places"] for c in p["place_bn"] + p["reason_bn"])
    # paurashavas are never called a union
    s = json.loads((out / "sirajganj-paurashava.json").read_text())
    assert "ইউনিয়ন" not in s["text"]["title"] and "পৌরসভা" in s["text"]["title"]
    # without NADINET_BASE_URL there is no QR code that goes nowhere
    base = gb.site_base_url()                                   # config/site.json (committed)
    if base:
        assert g["qr"]["field"]["url"] == f"{base}/f/{g['code']}" and g["qr"]["today"]["url"] == f"{base}/t/{g['code']}"
        assert all(q["ok_size"] and q["version"] <= 3 and q["bytes"] <= 42 for q in g["qr"].values())
    else:
        assert g["qr"]["field"] is None and g["qr"]["today"] is None


def test_every_committed_reason_has_a_bangla_template():
    bn = gb.BN()
    n = 0
    for f in glob.glob(str(ROOT / "app" / "public" / "data" / "predictions" / "2*.json")):
        for r in json.loads(Path(f).read_text()):
            for s in r.get("reasons") or []:
                assert bn.reason(s)
                n += 1
    assert n > 10_000


def test_unknown_reason_is_refused():
    with pytest.raises(ValueError):
        gb.BN().reason("Something the templates don't know")


def test_bangla_digits_and_dates():
    bn = gb.BN()
    assert bn.num("1,420") == "১,৪২০"
    import datetime as dt
    assert bn.date(dt.date(2023, 7, 12)) == "১২ জুলাই ২০২৩"


def test_wrap_model_matches_measured_lines():
    # line counts Chromium produced in the 77 mm column at 14 pt (scripts/check_print.mjs calibration)
    assert gb.text_lines("গোহালিয়াবাড়ী, পূর্ব তীর, ৬১.৩ কিমি") == 1
    assert gb.text_lines("নজরে রাখুন · বর্ষাকাল") == 1
    assert gb.text_lines("নজরে রাখুন · গত ৪ সপ্তাহে তীর ৩৫ মিটার সরেছে; সর্বশেষ ছবিতে আরও ৫০ মিটার (এখনো নিশ্চিত নয়)") >= 3


def test_paginate_respects_budgets():
    item = {"place_bn": "ক" * 30, "tier_bn": "নজরে রাখুন", "reason_bn": "খ" * 80}   # 1 + 4 lines
    h = gb.row_mm(item)
    pages = gb.paginate([item] * 12)
    assert sum(len(p) for p in pages) == 12
    assert len(pages[0]) * h <= gb.PAGE1_ROWS_MM
    assert all(len(p) * h <= gb.PAGEN_ROWS_MM for p in pages[1:])


def test_qr_urls_fit_version_3():
    codes = json.loads((ROOT / "app" / "public" / "data" / "print" / "unions.json").read_text())
    for c in codes:
        q = gb.qr(f"https://nadinet.vercel.app/f/{c['code']}")
        assert q["ok_size"] and q["version"] <= 3
