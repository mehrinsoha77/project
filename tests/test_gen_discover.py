"""Module 8: /discover numbers come from src/claims.py, never from the page source."""
import json
import os
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

pytest.importorskip("pandas")
import gen_discover as gd  # noqa: E402
from src import claims  # noqa: E402

COMMITTED = ROOT / "app" / "public" / "data" / "discover.json"
STAGE = ROOT / "app" / "src" / "components" / "discover" / "Stage.tsx"


@pytest.fixture(scope="module")
def built():
    os.environ.pop("NADINET_BASE_URL", None)
    return gd.build(None)


def test_numbers_match_the_ledger_functions(built):
    f, days, rp = claims.finding(), claims.test_days(), claims.replay()
    assert built["finding"]["hero"] == f"{round(f['all']['pct'])}%"
    assert f"{f['all']['n']:,}" in built["finding"]["caption"] and f"{f['all']['back']:,}" in built["finding"]["caption"]
    assert built["finding"]["back_squares"] == round(f["all"]["pct"])
    assert built["replay"]["counter_model"] == f"{rp['model']}/{rp['k']}"
    assert built["replay"]["counter_usual"] == f"{rp['usual']}/{rp['k']}"
    assert f"{days['tied_or_beat']} of {days['n']}" in built["series"]["caption"]
    assert built["series"]["rows"] == days["rows"]


def test_replay_is_12_jul_to_its_target_pass(built):
    r = built["replay"]
    assert r["date"] == "2023-07-12" and r["target"] == "2023-08-05"
    assert r["ticks"][0] == "12 Jul 2023" and r["ticks"][-1] == "5 Aug 2023"
    assert sum(p["hit"] for p in r["maps"]["model"]) == r["model"]
    assert sum(p["hit"] for p in r["maps"]["usual"]) == r["usual"]
    assert len(r["maps"]["model"]) == len(r["maps"]["usual"]) == r["k"]


def test_pins_do_not_overlap_and_stay_on_the_map(built):
    m = built["replay"]["maps"]
    for key in ("model", "usual"):
        P = m[key]
        for i, a in enumerate(P):
            assert 0 <= a["x"] <= m["w"] and 0 <= a["y"] <= m["h"]
            for b in P[i + 1:]:
                assert (a["x"] - b["x"]) ** 2 + (a["y"] - b["y"]) ** 2 >= 14 ** 2


def test_headline_waits_for_f1(built):
    if not claims.f1_status()["run"]:
        assert built["finding"]["headline"].endswith("comes back.")
        assert "not run yet" in built["finding"]["cause"]


def test_no_qr_without_a_public_address(built):
    assert built["evidence"]["qr"] is None


def test_committed_file_is_current():
    import gen_brief
    os.environ.pop("NADINET_BASE_URL", None)
    built = gd.build(gen_brief.site_base_url())          # the committed file uses config/site.json
    have = json.loads(COMMITTED.read_text())
    for d in (have, built):
        d.pop("generated"), d.pop("git_rev")
    assert have == built, "run: python scripts/gen_discover.py"


def test_no_claim_number_is_typed_into_the_page():
    """Layout coordinates are numbers too, so look only at what is shown: string literals and JSX text."""
    src = STAGE.read_text()
    code = re.sub(r"/\*.*?\*/|//[^\n]*", "", src, flags=re.S)
    shown = re.findall(r'"([^"\n]*)"', code) + re.findall(r"`([^`]*)`", code) + re.findall(r">([^<>{}]+)<", code)
    text = "\n".join(shown)
    for typed in (r"\b56%?", r"26,099", r"14,711", r"\b9/20", r"\b0/20", r"\b64 of 65", r"8\.46", r"0\.82",
                  r"2023-07-12", r"Aug 2023", r"\b61%", r"\b54%", r"\b20 places"):
        assert not re.search(typed, text), typed
