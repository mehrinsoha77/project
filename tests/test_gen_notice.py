"""U7 community notice: approval gate, Highest-only, verified-village rule, wording rules."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location("gen_notice", ROOT / "scripts" / "gen_notice.py")
gn = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gn)


def _approval(tmp_path, date="2023-07-24", seg="E-61100", name="Md. Example Officer", role="UNO"):
    p = tmp_path / "audit.jsonl"
    p.write_text(json.dumps({"alert": {"segment_ids": [seg], "forecast_date": date},
                             "approval": {"official_name": name, "role": role,
                                          "approved_at": "2023-07-25T10:00:00+06:00"}}) + "\n")
    return p


def test_no_approval_no_notice(tmp_path, monkeypatch):
    monkeypatch.setattr(gn, "AUDIT", tmp_path / "missing.jsonl")
    assert gn.main(["--date", "2023-07-24", "--segment", "E-61100", "--out", str(tmp_path / "n")]) == 4
    assert not (tmp_path / "n").exists()


def test_approval_needs_a_named_official_and_role(tmp_path, monkeypatch):
    monkeypatch.setattr(gn, "AUDIT", _approval(tmp_path, name="X", role="UNO"))
    assert gn.main(["--date", "2023-07-24", "--segment", "E-61100", "--out", str(tmp_path / "n")]) == 4


def test_only_highest_places_get_a_notice(tmp_path, monkeypatch):
    # E-61300 was on the 12 Jul 2023 list as Watch, never Highest
    monkeypatch.setattr(gn, "AUDIT", _approval(tmp_path, date="2023-07-12", seg="E-61300"))
    assert gn.main(["--date", "2023-07-12", "--segment", "E-61300", "--out", str(tmp_path / "n")]) == 4


def test_live_notice_refused_until_the_village_is_verified(tmp_path, monkeypatch):
    monkeypatch.setattr(gn, "AUDIT", _approval(tmp_path))
    assert gn.main(["--date", "2023-07-24", "--segment", "E-61100", "--out", str(tmp_path / "n")]) == 4


def test_demo_notice_is_marked_and_follows_the_wording_rules(tmp_path):
    assert gn.main(["--date", "2023-07-24", "--segment", "E-61100", "--demo", "--out", str(tmp_path / "n")]) == 0
    d = json.loads((tmp_path / "n" / "gohaliabari" / "2023-07-24-e-61100.json").read_text())
    t = d["text"]
    assert d["demo"] is True and "আসল সতর্কবার্তা নয়" in t["foot"]
    assert t["caution"] == "অন্য জায়গাও ভাঙতে পারে — তীরের কাছে সাবধান থাকুন"
    sheet = " ".join([t["headline"], *t["actions"], t["approval"], t["call"], t["report"], t["caution"], t["foot"]])
    assert "%" not in sheet and "E-61100" not in sheet and "৳" not in sheet      # no percentages, no stretch IDs
    assert not any(c.isascii() and c.isdigit() for c in sheet)                   # Bengali digits only
    assert len(d["pictograms"]) == 3


def test_genitive():
    assert gn.genitive("গোহালিয়াবাড়ী") == "গোহালিয়াবাড়ীর"
    assert gn.genitive("গোহালিয়াবাড়ী ইউনিয়ন") == "গোহালিয়াবাড়ী ইউনিয়নের"
    assert gn.genitive("সিরাজগঞ্জ পৌরসভা") == "সিরাজগঞ্জ পৌরসভার"
