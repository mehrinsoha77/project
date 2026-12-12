"""U1b: names reach paper only after a second person agrees on >= 36 of 40."""
import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import import_village_ranges as ivr  # noqa: E402


@pytest.fixture(scope="module")
def places():
    return json.loads(ivr.PLACES.read_text())


def test_frequent_is_the_173(places):
    assert len(ivr.frequent()) == 173


def _labels(tmp_path, places):
    sheet = ivr.write_sheet(places, ivr.frequent(), tmp_path / "label.csv")
    rows = ivr.read_csv(sheet)
    for r in rows:  # a fake labeller: one name per 1 km of bank
        r["village_bn"] = f"গ্রাম-{r['bank']}{int(float(r['km']))}"
    return rows


def _check(tmp_path, labels, agree):
    rows = ivr.read_csv(ivr.write_check(labels, tmp_path / "check.csv"))
    for k, r in enumerate(rows):
        r["agree_Y_or_N"] = "Y" if k < agree else "N"
    return rows


def test_36_of_40_verifies(tmp_path, places):
    labels = _labels(tmp_path, places)
    out = ivr.apply(copy.deepcopy(places), labels, _check(tmp_path, labels, 36), "resident", "teacher")
    v = [s for s in out["segments"] if s["verification_status"] == "VERIFIED"]
    assert len(v) == 173 and out["u1b"]["passed"]
    s = next(x for x in v if x["segment_id"] == labels[0]["segment_id"])
    assert s["village_range_start_km"] <= s["km"] <= s["village_range_end_km"]


def test_35_of_40_does_not(tmp_path, places):
    labels = _labels(tmp_path, places)
    out = ivr.apply(copy.deepcopy(places), labels, _check(tmp_path, labels, 35), "resident", "teacher")
    assert not any(s["verification_status"] == "VERIFIED" for s in out["segments"])
    assert sum(s["verification_status"] == "LABELLED" for s in out["segments"]) == 173


def test_blank_answers_refused(tmp_path, places):
    labels = _labels(tmp_path, places)
    check = _check(tmp_path, labels, 40)
    check[3]["agree_Y_or_N"] = ""
    with pytest.raises(SystemExit):
        ivr.apply(copy.deepcopy(places), labels, check, "resident", "teacher")
